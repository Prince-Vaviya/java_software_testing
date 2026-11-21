
# Case Study 81
## Language Preservation Through Tokenization and Cross-Lingual Embeddings

### Languages
English, Hindi, Gujarati and Marathi.

### Dataset
- 30 parallel sentence sets
- 120 sentences
- 6 application domains
- Independent linguistic validation: Pending

### Tokenizers
1. GPT-2 — Byte-level BPE
2. mT5 — SentencePiece Unigram
3. mBERT — WordPiece

### Embedding Models
1. paraphrase-multilingual-MiniLM-L12-v2
2. LaBSE

### Experiments
- Token count, characters per token and bytes per token
- Indic-language token premium
- Monthly token cost estimation
- Unusual tokenization inspection
- Cross-lingual cosine similarity
- Within-language non-matching similarity
- English retrieval at Rank 1 and Rank 3

### Main Findings
- mT5 achieved the lowest token premium across the three Indic languages.
- LaBSE achieved 100% Rank 1 retrieval accuracy on 90 translated queries.
- MiniLM achieved 93.33% overall Rank 1 retrieval accuracy.

### Limitations
- Dataset contains only 30 parallel sentence sets.
- Translation validation is pending.
- Different-domain pairs are not guaranteed to be semantically unrelated.
- Retrieval results are exploratory.
- Selected languages differ from the original assignment specification.

### Cost Assumption
Illustrative rate: INR 100 per million input tokens.
This is not a current provider price quotation.

### Recommendation
Use mT5 for token efficiency and LaBSE for cross-lingual retrieval
in the tested pilot setting, subject to further validation.
