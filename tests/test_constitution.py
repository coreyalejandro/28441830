from proactive.constitution import load_constitution

def test_load_constitution_basic():
    const = load_constitution()
    assert const.version >= 1
