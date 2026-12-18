# Tracing the original run to the publication copy

The original local commits used a personal email address. Before publication,
a ChatGPT-assisted local export replaced the author and committer email with
the owner's GitHub noreply address. The original IDs in the experiment logs
are unchanged. Look up an original ID here to find the corresponding public
commit. The baseline on main and the contribution branch keep their original
relationship. The export preserved names, timestamps, messages, order and
every file tree. It checked the trees locally before adding this note.

To verify a snapshot, run `git rev-parse <public-id>^{tree}` with a public ID
from this table and compare the output with the last column. The original
commits stay in the private local repository. The map records the exporter's
comparison and does not independently authenticate the original metadata.
The export and later maintenance commits are outside this table.

| Original ID in records | Public commit | Shared Git tree |
|---|---|---|
| `f4bb7a9c4d61f7185aabcd792334f6f38b954a16` | `fdef9efe71b55dd957d7460b4fe4278b686e1a25` | `4622ef56560876af37733125b5d99e7c7fd6e337` |
| `0a41cc6c0194f309050a9ef19b239ac69955b1f5` | `dadfa14e765a530b03ff22a5d373b50a866f8ef1` | `290f5e9dc0e50af9dc6b119daf30829cac501669` |
| `a110b93bb2b33087d3497140b81ea8ea0746766f` | `689757905d635e46db344c2b4b5cd1de94b797fa` | `a3b3085099251e462cdf7f1dd57576cfb5c439c7` |
| `0b45c70813de9f29f158d081ba9dcfbcdb3be433` | `c27a881ec7f7057df653433265a32848fcfe09ba` | `ab35ca1e70e997de8a7a5545c182bf0cfba6835b` |
| `a965c2614f288723885f8c60c1a8be896a76854e` | `a6801b1e73a32d570b675fe9c44544e5fcfa606b` | `68823db54eb225870edfdf164d9fbd2c30497ccb` |
| `fa27c6b14f4705568f3a2b6fd0ea412ec4e4d7c2` | `74094f6e87c62f84fdb81bc1eaf151786573aea7` | `f7b2224587cbea6139135b42065ba1da125afc07` |
| `58e71dc6f6e8fbdcddc8bf061ce71466c981f57d` | `f6a715049587997a56e403ce1311d2576f028c41` | `b10878b8be8eef60ab0762132c54dd8fbf5b240f` |
| `7f2877e24809da1c1411bbfec484f9e7212ef2d7` | `e39d685f21330c44388143b596ccd0f8e03d0b6d` | `52726200ebe8ce13a64e6d53aee377d7845ec9bb` |
| `c90e04a74a8651ae31d41fe59ee42944b7b139ac` | `207f5d3d90c3e11ef8bcbc1744e3d310475e9084` | `a2b137ef763b27993fc3c5fff08e37afd8dbbd24` |
| `8f84ba8a78141ea3ba5af4dd84f48d2ee6b398a0` | `a3eb36d5956dbe942b4fb333b738c17f468bc9a4` | `c5571cdd78abb3c0006a7a372849d321a7bd6828` |
| `d0f5fb5930156dc79569cd40ff3fe954546482d0` | `b467623ede83af206fb81fba684cef8b82eca871` | `a30572c567583d41c14bd9e89bf625877fd95d72` |
| `65f9189bf3cafb573f685f50bbdb3852d2a79064` | `199b768b4a2f6b4495549068530ff6ce738e33b3` | `282f64c5d21dadebef02f0e944d8f83bfbf929a0` |
| `06d1f761d1b6ae5358ef8a9a266f41409a21ba1c` | `beeea8764f8e89c495a985e703ebbe1caffc5a40` | `bedecf3e6b8a30995b431abb1424a21dc8e78bcd` |
| `fb1042d19ab654944deac01f59b2d9b8ac14053e` | `db0e4f0dcf9f8a2ff65d3f41a1967a67f3199c51` | `40ca14baa5704aa52e93142283ac7859e2a380ff` |
| `146e6f70427a9eb10cc67f32bb49aec8351ce741` | `ba81e3766d1d3201379c83167d825e4bfdb4e657` | `5ee2357f2ffd604d54ea349e660c62400d863948` |
| `a08beff174088f01bf215bef52b5bbd6de1579ee` | `aca42c0a301d8245074d54029194fc53382e74f0` | `ba88f21dcda1db7ae6f389849526d2aab7a4001d` |
| `e224ae684d20383d6b3eae7b3424505321e2e309` | `a8a6c690a8d2038bfa9da372d08e86277bdb742a` | `00864286cc80adebf38ba732842b22f41ecb583b` |
| `6ef0f304dceb797d4910b7157295a5479d488fe6` | `2e99932684f9d5222e5caad1739224ca326ea3f4` | `99721f1d33c5c300b9069f77d4d2a3817ad58fed` |
