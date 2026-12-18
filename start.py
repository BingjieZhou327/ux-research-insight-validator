"""Start the local UX Research Insight Validator."""
import sys
if __name__=='__main__':
    if sys.version_info < (3,10):
        sys.exit('Use Python 3.10 or later.')
    from scripts.insight_app import main
    sys.exit(main())
