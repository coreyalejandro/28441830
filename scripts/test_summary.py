"""Print a one-line test summary from results/junit.xml (for CI job summaries)."""
import xml.etree.ElementTree as ET
r = ET.parse("results/junit.xml").getroot()
s = r if r.tag == "testsuite" else r[0]
print(f"## Tests: {s.get('tests')} run, {s.get('failures')} failed, {s.get('errors')} errors, {s.get('skipped')} skipped")
