import torch
import matplotlib.pyplot as plt

words = open("names.txt").read().splitlines()

min_len = min(len(w) for w in words)
max_len = max(len(w) for w in words)

b = {} # bigram counts
for w in words:
    chs = ['<S>'] + list(w) + ['<E>']
    for ch1, ch2 in zip(chs, chs[1:]):
        bigram = (ch1, ch2)
        b[bigram] = b.get(bigram, 0) + 1
print(len(b), "unique bigrams")
x = sorted(b.items(), key = lambda kv:-kv[1])

N = torch.zeros((28, 28), dtype=torch.int32)

chars = sorted(list(set(''.join(words))))
stoi = {s:i+1 for i,s in enumerate(chars)}
stoi['.'] = 0
itos = {i:s for s,i in stoi.items()}
print(stoi)
print(itos)

for w in words:
    chs = ['.'] + list(w) + ['.']
    for ch1, ch2 in zip(chs, chs[1:]):
        ix1 = stoi[ch1]
        ix2 = stoi[ch2]
        N[ix1, ix2] += 1

itos = {i:s for s,i in stoi.items()}
plt.figure(figsize=(16,16))
plt.imshow(N, cmap='Blues')
for i in range(27):
    for j in range(27):
        chstr = itos[i] + itos[j]
        plt.text(j, i, chstr + "\n" + str(N[i,j].item()), ha='center', va='center', color='gray' if N[i,j].item() < 100 else 'white')
plt.axis('off')
plt.savefig("bigram_counts.png")

p = N[0].float()
p /= p.sum()
print(p)  # print the first 10 probabilities for the start character

g = torch.Generator().manual_seed(2147483647)
p = torch.rand(3, generator=g)
p = p / p.sum()
print(p)  # print the normalized random probabilities for 3 characters

tm = torch.multinomial(p, num_samples=100, replacement=True, generator=g)
print(tm)
ix = 0
for i in range(10):
    out = []
    while True:
        p = N[ix].float()
        p = p / p.sum();
        ix = torch.multinomial(p, num_samples=1, replacement=True, generator=g).item()
        out.append(itos[ix])
        if ix == 0:
            break
    print(''.join(out))
