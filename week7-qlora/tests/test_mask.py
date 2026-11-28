from unittest.mock import Mock

import pytest

from week7_qlora.train import encode_example


def test_loss_only_on_label_and_eos():
    tokenizer = Mock(eos_token_id=3)
    tokenizer.apply_chat_template.return_value = [1, 2]
    tokenizer.encode.return_value = [4]
    result = encode_example(tokenizer, "ticket", "access", 4)
    assert result == {"input_ids": [1, 2, 4, 3], "labels": [-100, -100, 4, 3]}
    with pytest.raises(ValueError, match="context budget"):
        encode_example(tokenizer, "ticket", "access", 3)
