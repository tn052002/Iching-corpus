"""Exercise the actual relay shell without network access."""
import subprocess
import unittest
from pathlib import Path
from textwrap import dedent


class RelayTest(unittest.TestCase):
    def test_comment(self):
        script = dedent(Path(".github/workflows/editorial-v2.yml").read_text().split("run: |\n")[-1])
        stub = """
        GITHUB_STEP_SUMMARY=/dev/null
        GITHUB_REPOSITORY=owner/repo
        GITHUB_EVENT_NAME=push
        GITHUB_SHA=1234
        python3() { echo "$1" >/dev/null; echo "$signal_stub"; }
        gh() {
          case "$1 $2" in
            'pr list') echo 1 ;;
            'pr comment') echo "${!#}" ;;
            'api --paginate') echo "$past" ;;
            *) exit 9 ;;
          esac
        }
        """
        signal="TOKA_V2_EDITORIAL_REWORK hex=01 retry=3"
        body=signal+" sha=1234"
        for value,history,expected in [(signal,"",body),(signal,body,""),("TOKA_V2_WAIT hex=01","","")]:
            out=subprocess.check_output(["bash","-c",stub+script],
                                        env={"signal_stub":value,"past":history,"PATH":"/usr/bin:/bin"},text=True)
            self.assertEqual(out.strip(),expected)
