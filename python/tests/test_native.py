import pytest

import lzokay


@pytest.mark.parametrize(
    "data",
    [
        b"Hello World",
        (
            b"Hello Worldello Worldello Worldello Worldello Worldello Worldello Worldello "
            b"Worldello Worldello Worldello Worldello Worldello Worldello Worldello World"
        ),
    ],
)
def test_compress_and_decompress(data):
    compressed = lzokay.compress(data)

    decompressed = lzokay.decompress(compressed, len(data))

    assert decompressed == data


def test_output_overrun_decompress():
    compressed = lzokay.compress(b"Hello World")

    with pytest.raises(lzokay.OutputOverrunError):
        lzokay.decompress(compressed, 1)


def test_input_overrun_decompress():
    with pytest.raises(lzokay.InputOverrunError):
        lzokay.decompress(b"", 1)


def test_input_not_consumed_decompress():
    compressed = lzokay.compress(b"Hello World")

    with pytest.raises(lzokay.InputNotConsumedError):
        lzokay.decompress(compressed + b"00000000000", len(compressed))


def test_decompress_returns_only_decompressed_bytes():
    data = b"Hello World"
    compressed = lzokay.compress(data)

    # A caller that reserves more room than the payload needs must get the
    # decompressed bytes back, not the unused tail of the buffer.
    assert lzokay.decompress(compressed, len(data) + 29) == data

def test_decompress_exact_fit_buffer_returns_payload():
    data = b"Hello World"
    compressed = lzokay.compress(data)

    assert lzokay.decompress(compressed, len(data)) == data


def test_decompress_empty_payload_with_zero_buffer():
    # The canonical empty LZO1X stream, independent of what compress produces.
    empty_stream = bytes.fromhex("110000")

    assert lzokay.decompress(empty_stream, 0) == b""


def test_decompress_zero_buffer_with_non_empty_payload_raises():
    compressed = bytes.fromhex("1c48656c6c6f20576f726c64110000")

    with pytest.raises(lzokay.OutputOverrunError):
        lzokay.decompress(compressed, 0)

def test_decompress_empty_payload_with_room_to_spare():
    # The canonical empty stream with a buffer larger than the payload.
    assert lzokay.decompress(bytes.fromhex("110000"), 16) == b""
