# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors

"""Regression probe for MeteorJSON's yyjson value tags."""

import meteorjson


def check_equal(label: str, actual: object, expected: object) -> None:
    if actual != expected or type(actual) is not type(expected):
        raise AssertionError(
            f"{label}: got {actual!r} ({type(actual).__name__}), "
            f"expected {expected!r} ({type(expected).__name__})"
        )


def main() -> None:
    check_equal(
        "nested plain strings",
        meteorjson.loads('{"result":"ok","data":{"status":"ready"}}'),
        {"result": "ok", "data": {"status": "ready"}},
    )
    check_equal(
        "escaped string",
        meteorjson.loads(r'"quote: \"; line: \n; slash: \\"'),
        'quote: "; line: \n; slash: \\',
    )
    check_equal(
        "unicode string",
        meteorjson.loads('"snowman ☃ and emoji 😀"'),
        "snowman ☃ and emoji 😀",
    )
    check_equal("short string", meteorjson.loads('"x"'), "x")
    long_string = "x" * 65536
    check_equal(
        "long string",
        meteorjson.loads('"' + long_string + '"'),
        long_string,
    )

    check_equal("positive integer", meteorjson.loads("42"), 42)
    check_equal("negative integer", meteorjson.loads("-9223372036854775808"), -(2**63))
    check_equal(
        "large unsigned integer",
        meteorjson.loads("18446744073709551615"),
        2**64 - 1,
    )
    check_equal("float", meteorjson.loads("1.25"), 1.25)
    check_equal("true", meteorjson.loads("true"), True)
    check_equal("false", meteorjson.loads("false"), False)
    check_equal("null", meteorjson.loads("null"), None)
    check_equal(
        "top-level array",
        meteorjson.loads('["ok",true,1,1.25]'),
        ["ok", True, 1, 1.25],
    )

    print("PASS meteorjson JSON scalar and nested value probe")


if __name__ == "__main__":
    main()
