// Optional Node 18+ unit test. A small object stub exercises the template's
// state transitions and exports without a browser or any live server.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')
const cp = require('node:child_process')
const path = require('node:path')
const cwd = path.resolve(__dirname,'..')
const html = fs.readFileSync(path.join(cwd,'scripts','insight.html'),'utf8')
const script = html.split('<script>')[1].split('</script>')[0].replace('@@TOKEN@@','test-only')
const data = cp.execFileSync('python3',['-c',
   "from scripts import insight as c; import json; a=c.analyze(c.read(c.EXAMPLE),'offline',{}); a.update(audit_file='fixture.json',time_utc='fixture'); print(json.dumps(a))"],{cwd,encoding:'utf8'})
function element() {
  return {
    value:'',style:{},children:[],dataset:{},scrollTop:0,
    append(...entries){this.children.push(...entries)},
    replaceChildren(){this.children=[]},
    showModal(){this.open=true},close(){this.open=false},
    getBoundingClientRect(){return {top:1,bottom:11}},
    add(){},scrollIntoView(){},querySelector(){return null},querySelectorAll(){return []},
    click(){},classList:{toggle(){}}
  }
}
const elements={}
const el=k=>elements[k]??=element()
el('filter').value='all'
el('data').textContent=data
const ctx=vm.createContext({
  window:{addEventListener(){}},document:{getElementById:el,createElement:element,
    querySelector:el,querySelectorAll:()=>[],addEventListener(){}},
  Option:class{},scrollTo(){},setTimeout(){},clearTimeout(){},confirm:()=>true
})
const call=code=>vm.runInContext(code,ctx)
call(script)
assert.match(el('stats').textContent,/40 of 40/)
assert.match(el('body').innerHTML,/D-P03-Q1/)
call('go(1,1)')
assert.match(el('body').innerHTML,/Privacy controls/)
call('go(3)')
assert.match(el('body').innerHTML,/P05/)
call("annotate(a.study.answers[0].source_id,'Qualification');go(3,2)")
assert.match(el('body').innerHTML,/Evidence you selected/)
el('note').value='Verify the speaker'
el('state').value='Revise'
el('state').oninput()
assert.equal(el('reviewed').textContent,'1 of 5 reviewed')
call('go(0);go(3,2)')
assert.match(el('body').innerHTML,/Verify the speaker/)
el('filter').value='cite'
el('filter').onchange()
assert.equal(call('filter().length'),2)
call('download=(name,data)=>{window.out={name,data}}')
el('savebrief').onclick()
assert.match(ctx.window.out.data,/Qualification/)
assert.match(ctx.window.out.data,/Verify the speaker/)
assert.equal(call('validNotes({row1:{state:"Keep",note:"",edit:"",pins:[{sid:"noSuchId",basis:"Context"}]}},a)'),false)
call("decision(3).edit='<img src=x onerror=alert(1)>'")
assert.doesNotMatch(call('brief()'),/<img/)
assert.match(call('brief()'),/&lt;img/)
el('savemd').onclick()
assert.match(ctx.window.out.data,/Reviewer link/)
assert.match(ctx.window.out.data,/Verify the speaker/)
el('savejson').onclick()
const saved=JSON.stringify(ctx.window.out.data)
assert.match(saved,/Revise/)
;(async()=>{
  call('decisions={}')
  await el('restorefile').onchange({target:{files:[{size:saved.length,text:async()=>saved}]}})
  assert.equal(call('decision(3).pins[0].basis'),'Qualification')
  assert.equal(call('decision(3).note'),'Verify the speaker')
  el('input').onclick()
  assert.equal(el('editor').open,true)
  el('rawanswers').value='Q: What is useful?\nP01: I need captions.\nP02: I do not need captions.'
  el('rawclaims').value='Every participant needs captions.\nP01 said, "I need captions."'
  el('convert').onclick()
  assert.equal(call('draft.answers[1].text'),'I do not need captions.')
  assert.equal(call('draft.cases[1].claimed_citations[0].participant_id'),'P01')
  assert.equal(call('draft.cases[1].claimed_citations[0].quote'),'I need captions.')
  assert.throws(()=>call("fromText('unlabeled source','Claim')"))
  console.log('PASS | Pasted interviews and findings | IDs, quotes, invalid line rejection')
  el('blank').onclick()
  assert.equal(call('draft.answers.length'),1)
  call('editorTab=1;form();editorTab=2;form()')
  el('engine').value='live'
  el('engine').onchange()
  await el('run').onclick()
  assert.match(el('error').textContent,/Confirm one/)
  ctx.fetch=async()=>({ok:false,json:async()=>({error:'test failure'})})
  el('engine').value='offline'
  await el('run').onclick()
  assert.match(el('error').textContent,/Previous results are unchanged/)
  assert.equal(call('a.rows.length'),5)
  const archive=JSON.parse(cp.execFileSync('python3',['-c',
    "from scripts import insight as c; import json; a=c.analyze(c.benchmark(),'saved',{}); a.update(audit_file='fixture.json',time_utc='fixture'); print(json.dumps(a))"],{cwd,encoding:'utf8'}))
  ctx.fetch=async p=>({ok:true,json:async()=>p==='/inputs'?archive.study:{audit:archive}})
  await el('replay').onclick()
  assert.match(el('comparison').innerHTML,/11\/12/)
  assert.match(el('body').innerHTML,/The quotation belongs to P05/)
  assert.match(el('turns').innerHTML,/E-P01-Q2/)
  assert.match(el('turns').innerHTML,/E-P05-Q2/)
  assert.equal(call('r().case_id'),'T05')
  call('go(11)')
  assert.match(el('turns').innerHTML,/E-P05-Q3/)
  assert.match(el('body').innerHTML,/premium subscription/)
  console.log('PASS | Saved model replay | sensitivity table, T05 source comparison, T12 attribution')
  console.log('PASS | UI logic with stubs | finding, cue, reviewer notes, filters, exports, restore, editor, consent, error')
})().catch(e=>{console.error(e);process.exitCode=1})
