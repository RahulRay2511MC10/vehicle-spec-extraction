# Vehicle Specification Extraction System

An LLM-powered information extraction system that retrieves and extracts structured vehicle specifications from automotive service manuals.

The system uses **hybrid information retrieval, vector embeddings, FAISS, BM25, and an LLM with structured output** to extract torque specifications, fluid capacities, and part numbers from a vehicle workshop manual.

## 1. Project Overview

Automotive workshop manuals contain large amounts of technical information distributed across hundreds of pages. Finding a specific torque value, fluid capacity, or replacement part number manually can be time-consuming.

This project automates that process by allowing users to submit natural-language queries and receive structured answers supported by source-page evidence.

**Input:** A natural-language question about vehicle specifications.

**Output:** Structured JSON containing the extracted specification, source page, and validation results.

### Supported specifications

- Torque specifications
- Fluid types and capacities
- Automotive part numbers

**Manual used:** 2014 Ford F-150 Workshop Manual.

**Scope:** Text-based extraction. Images and diagrams are not processed.

## 2. System Architecture

The system follows a Retrieval-Augmented Generation (RAG) architecture.

```text
             Workshop Manual PDF
                      |
                      v
               PDF Text Extraction
                   (PyMuPDF)
                      |
                      v
                Text Cleaning
                      |
                      v
                 Text Chunking
                      |
                      v
              Embedding Generation
             (text-embedding-3-small)
                      |
                      v
                FAISS Vector Store
                      |
                      v
              User Query from UI
                      |
                      v
              Hybrid Retrieval
              /             \
       Semantic Search     BM25 Search
              \             /
                      |
                      v
                RRF Fusion
                      |
                      v
               Context Retrieval
                      |
                      v
             LLM Structured Extraction
                 (Pydantic)
                      |
                      v
                  Validation
              /               \
       Rule-Based Checks     LLM Judge
              \               /
                      |
                      v
               Structured Output
                      |
                      v
                Streamlit UI
```

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| PyMuPDF | PDF text extraction |
| LangChain | Text splitting and LLM integration |
| OpenAI Embeddings | Text embedding generation |
| FAISS | Vector similarity search |
| BM25 | Keyword-based retrieval |
| Reciprocal Rank Fusion | Combining retrieval results |
| Pydantic | Structured output validation |
| GPT-4.1-mini | Specification extraction and LLM judging |
| Streamlit | User interface |
| Pandas / NumPy | Data processing |

## 4. Implementation Details

### 4.1 PDF Extraction

PyMuPDF extracts text from each page of the workshop manual.

Page-level metadata is preserved, including:
- Source PDF filename
- Page number
- Extracted text

**Extraction results:**
- Total pages processed: 852
- Pages containing text: 852
- Total extracted characters: 856,936

### 4.2 Text Cleaning

The extracted text is cleaned to remove unnecessary formatting artifacts while preserving meaningful technical content.

Cleaning operations include:
- Normalizing line endings
- Removing tab characters
- Removing repeated spaces
- Cleaning PDF bullet artifacts
- Reducing excessive blank lines

### 4.3 Text Chunking

The cleaned text is divided into smaller chunks using LangChain's `RecursiveCharacterTextSplitter`.

| Parameter | Value |
|---|---:|
| Chunk size | 1,000 characters |
| Chunk overlap | 200 characters |
| Total chunks | 1,337 |

Each chunk retains its original page metadata.

### 4.4 Embedding Generation and Vector Storage

The embedding model `text-embedding-3-small` converts text chunks into numerical vectors.

- Embedding dimension: 1,536
- Vector database: FAISS
- Similarity approach: Cosine similarity using normalized vectors and inner-product search.

### 4.5 Hybrid Retrieval

The system combines two retrieval techniques.

**Semantic Search**

FAISS retrieves chunks based on semantic similarity between the user's query and the embedded manual content.

**BM25 Search**

BM25 retrieves chunks based on keyword relevance. This helps with technical terms, component names, and part numbers.

**Reciprocal Rank Fusion (RRF)**

The results from both retrieval methods are combined using Reciprocal Rank Fusion to improve retrieval quality.

The hybrid approach performed better than semantic retrieval alone in the initial retrieval evaluation.

### 4.6 LLM-Based Structured Extraction

The retrieved context is passed to GPT-4.1-mini.

Pydantic structured output ensures that the response follows a predefined schema.

The output supports:

- Specification type
- Component
- Vehicle
- Torque value and unit
- Equivalent torque value and unit
- Fluid name
- Fluid capacity and unit
- Equivalent capacity and unit
- Part number
- Source page

The extraction prompt instructs the model to use only the supplied evidence and avoid inventing missing specifications.

### 4.7 Validation

The extracted information is checked using two validation mechanisms.

**Rule-Based Validation**

Checks include:
- Whether the extracted value appears in the evidence
- Whether the unit matches
- Whether the component matches
- Whether the vehicle and brake configuration match where applicable
- Whether the source evidence supports the extracted specification

**LLM-Based Validation**

A separate validation step evaluates the factual correctness of the extracted answer against the retrieved evidence.

The two validation results are combined:

| Rule-Based | LLM Judge | Final Status |
|---|---|---|
| Pass | Pass | Accepted |
| Fail | Fail | Rejected |
| Pass | Fail | Needs Review |
| Fail | Pass | Needs Review |

This conservative approach avoids automatically accepting answers when the validation mechanisms disagree.

## 5. Evaluation Results

The extraction pipeline was evaluated using manually prepared ground-truth records from the workshop manual.

One unavailable specification was excluded from evaluation.

### Overall results

| Metric | Result |
|---|---:|
| Total ground-truth records | 27 |
| Evaluated records | 26 |
| Skipped unavailable records | 1 |
| Exact-match accuracy | **80.77%** |

### Category-wise performance

| Specification Type | Correct | Evaluated | Accuracy |
|---|---:|---:|---:|
| Torque | 13 | 13 | 100% |
| Fluid Capacity | 3 | 5 | 60% |
| Part Number | 5 | 8 | 62.5% |
| **Overall** | **21** | **26** | **80.77%** |

### Field-level observations

- Torque values, units, equivalent values, components, vehicle information, and source pages achieved 100% accuracy in the evaluated torque records.
- Fluid capacity values and units achieved 100% accuracy.
- Part-number extraction achieved 87.5% accuracy.
- Some errors involved component naming, source-page selection, and part-number extraction.

### Validation distribution

| Validation Status | Count |
|---|---:|
| Accepted | 11 |
| Needs Review | 15 |
| Rejected | 0 |

**Note:** Exact-match accuracy and validation status measure different things. Exact match compares predictions against the ground truth, whereas validation status represents the system's evidence-based validation decision.

## 6. Streamlit Application

The project includes a Streamlit interface with two main sections.

**Specification Extraction**
- Enter a natural-language question.
- View extracted vehicle specifications.
- View source-page information.
- Inspect validation results.
- View retrieved source evidence and structured JSON.

**Evaluation Report**
- View overall extraction accuracy.
- Compare category-wise performance.
- Inspect field-level accuracy.
- View validation status distribution.
- Inspect incorrect predictions.

### Run the application

```bash
streamlit run app.py
```

## 7. Project Structure

```text
vehicle-spec-extraction/
│
├── app.py
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
│
├── data/
│   ├── raw/
│   │   └── workshop_manual.pdf
│   │
│   ├── processed/
│   │   ├── extracted_text.json
│   │   ├── cleaned_text.json
│   │   ├── chunks.json
│   │   └── embedded_chunks.json
│   │
│   └── evaluation/
│       ├── ground_truth.json
│       └── extraction_results.json
│
├── vector_store/
│   ├── index.faiss
│   ├── metadata.pkl
│   ├── bm25_index.pkl
│   └── bm25_metadata.pkl
│
└── src/
    ├── ingestion/
    ├── chunking/
    ├── embeddings/
    ├── retrieval/
    ├── extraction/
    ├── validation/
    ├── evaluation/
    └── pipeline.py
```

## 8. Installation and Setup

### Step 1: Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd vehicle-spec-extraction
```

### Step 2: Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure the API key

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key
```

Never commit your `.env` file or expose your API key publicly.

### Step 5: Run the application

```bash
streamlit run app.py
```

**Note:** The application uses the pre-generated processed data and vector-store artifacts. If these artifacts are not included in the repository, the ingestion, chunking, embedding, and indexing stages must be run before launching the application.

## 9. Limitations

1. The current implementation focuses on one vehicle workshop manual.
2. Only text-based information is processed; diagrams and images are ignored.
3. Extraction quality depends on the relevance and completeness of retrieved context.
4. Similar component names and technical part-number formats can cause extraction errors.
5. LLM-based validation is not a guarantee of factual correctness.
6. Some extracted answers may require manual review.

## 10. Future Improvements

- Support multiple vehicle manuals and vehicle models.
- Improve technical part-number retrieval using specialized tokenization.
- Introduce metadata-aware retrieval.
- Improve component matching and source-page verification.
- Add OCR support for scanned workshop manuals.
- Expand automated evaluation with more ground-truth records.
- Explore reranking models to improve retrieval relevance.
- Add confidence calibration and more independent validation methods.

## 11. Conclusion

This project demonstrates an end-to-end RAG-based system for extracting structured automotive specifications from a large workshop manual.

By combining semantic retrieval, keyword-based retrieval, structured LLM extraction, and evidence-based validation, the system reduces the effort required to locate technical information in automotive documentation.

The evaluation achieved **80.77% exact-match accuracy across 26 evaluated records**, with perfect exact-match performance on the evaluated torque questions.

The project also demonstrates how retrieval and validation can be integrated into a practical application for domain-specific information extraction.

<img width="1280" height="832" alt="Screenshot 2026-12-20 at 11 44 06 AM" src="https://github.com/user-attachments/assets/b5fe34ec-944e-40e9-abe4-d0488aabbf5f" /><img width="1280" height="832" alt="Screenshot 2026-12-20 at 11 45 38 AM" src="https://github.com/user-attachments/assets/7a1f5b9b-3507-4992-8ed8-18423fcc6aa7" />
<img width="1280" height="832" alt="Screenshot 2026-12-20 at 11 45 16 AM" src="https://github.com/user-attachments/assets/25c26c8b-c78e-4308-82fb-2346a4f5f3e1" />
<img width="1280" height="832" alt="Screenshot 2026-12-20 at 11 45 03 AM" src="https://github.com/user-attachments/assets/a4748ec8-f697-4d53-a2bd-b78c48ec1605" />
