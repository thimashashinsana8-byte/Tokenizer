from tokenizer import tokenize, Tokenizer

text1 = "I don't like bad weather."
text2 = "The price is 25.50 dollars."
text3 = "The examination is on 2026-11-14."
text4 = "මගේ නම තිමාෂ් ආශිංසන 😊"

for t in (text1, text2, text3, text4):
    print(tokenize(t))

print("...............................")

tok = Tokenizer(lowercase=False)
tok.train("corpus.txt", vocab_size=5000, min_freq=1)
tok.save("vocab.json")
print(f"Vocabulary size: {len(tok)}  (unique tokens in file: {tok.unique_words_seen})")

tok = Tokenizer.load("vocab.json")
for t in (text1, text4):
    ids = tok.encode(t)
    print("\nText   :", t)
    print("Tokens :", tok.tokenize(t))
    print("IDs    :", ids)
    print("Decoded:", tok.decode(ids))

print("...............................")

while True:
    try:
        sentence = input("Enter a sentence: ").strip()
    except EOFError:
        break
    if not sentence:
        break
    result = tok.tokenize(sentence)
    print(result)
    print("IDs:", tok.encode(sentence))
    print(f"The number of tokens: {len(result)}")
