# The Transformer

![transformer-cover](img/transformer-cover.png)

## Sources

Based on the Stanford CME 295 lectures (Autumn 2025) [@stanford_cme295_2025].

## Tokenization

We want a model which handle text: first we need to represent text as numbers.

### How to define Unit of Text (Token)?

1. By words? 
     ![tokenization-word](img/tokenization-word.png)
   - Cons: words with different meaning (plural vs. singular, verbs conjugation etc.)
     could be very similar. Also, you need to know all words you'll see in prediction, otherwise
     you'll end up in a Out-Of-Vocabulary problem (OOV).
2. Sub-words?
     ![tokenization-subword](img/tokenization-subword.png)
   - Pro: compensate "word-based" tokenization cons. Less OOV risk (but still exists)
   - Cons: longer tokenization -> more effort in model inference/evaluation
3. Character level: too long and representation of a letter is meaningless
 
![tokenization-comparison](img/tokenization-comparison.png)

## Word (Token) Representation

One Hot Encoding vs. Learned Embedding
![one-hot-vs-embedding](img/one-hot-vs-embedding.png)
With OHE we would end up with different sentences being considered equal.

We need to learn embeddings of tokens from data: **Word2Vec**

### Word2Vec
NNs with proxy task over a corpus of text to predict nearby tokens given other tokens:
![word2vec-proxy-tasks](img/word2vec-proxy-tasks.png)
Basic assumptions: if your model can predict nearby tokens, this means ithas some 
understanding of language.

In the following example, we assume that the whole vocabulary is represented by tokens
in the reported sentence:
![word2vec-training-example](img/word2vec-training-example.png)

(in the example image, the model is in the training phase, and it is still making
a mistake: it is still not understanding that the next word is "teddy bear")

In training, the NNs learns how to predict the OHE representation of tokens.
At the end of training, the model embedded in the hidden layer a representation
which comes out the process of learning the language from text. 

![word2vec-embedding-space](img/word2vec-embedding-space.png)

### Recurrent Neural Networks (RNNs)

Language has a sequential nature: RNN. It takes into considerations the 
order in which tokens appears.
![rnn-tasks](img/rnn-tasks.png)

### LSTM
![lstm](img/lstm.png)

### Attention
![attention-motivation](img/attention-motivation.png)

#### Self Attention
![self-attention-qkv](img/self-attention-qkv.png)
High level intuition: all the sentence is used to predict the token, weighting
more the more similar tokens.

## Transformer

Attention layer is present both in the Encoder and in the Decoder. 

Since the attention mechanism does not account for order, a Positional
Encoding is added. 

### Encoder
**Multi-head attention layer**:
