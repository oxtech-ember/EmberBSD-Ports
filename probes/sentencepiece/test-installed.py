# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Exercise training and tokenization with the installed SentencePiece module."""

import io

import sentencepiece as sp


samples = ["rain over water", "warm red air", "water and air"] * 8
model = io.BytesIO()
sp.SentencePieceTrainer.train(
    sentence_iterator=iter(samples),
    model_writer=model,
    num_threads=1,
    model_type="bpe",
    vocab_size=32,
    hard_vocab_limit=False,
    shuffle_input_sentence=False,
)
tokenizer = sp.SentencePieceProcessor(model_proto=model.getvalue())
expected = samples[:3]
ids = tokenizer.encode(expected, out_type=int)
if not all(ids) or tokenizer.decode(ids) != expected:
    raise ValueError("SentencePiece round trip")
print("CHECK-SENTENCEPIECE", sp.__version__, tokenizer.vocab_size())
