from optlab.common import make_result, validate_result


def test_result_contract():
    ok = make_result([5, 4, 4], [6, 5, 5], [0, 0])
    assert validate_result(ok) == []
    assert any("non-increasing" in e for e in validate_result(make_result([4, 5], [6, 6], [0])))
    assert validate_result({"best_so_far": []})
