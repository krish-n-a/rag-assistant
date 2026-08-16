# RAG Assistant Project — Non-Technical Flow

## 1. Project Overview

This project is a **local AI-powered document question-answering system**.

A user can upload one or more PDF documents, and then ask questions about the information inside those documents.

The system does not simply send the entire PDF to an AI model. Instead, it first prepares the document in a way that makes searching faster and more accurate.

The main idea is:

**Upload document → break it into smaller parts → understand the meaning of each part → store them → find the most relevant parts for a question → ask the AI to answer only using those parts.**

This approach is called **RAG — Retrieval-Augmented Generation**.

---

## 2. Why RAG Is Used

Large language models are good at generating answers, but they do not automatically know the contents of private or newly uploaded documents.

RAG solves this problem by giving the AI the relevant information at the time a question is asked.

Instead of asking the AI:

> “What does Krishna's resume say about backend development?”

without any context, our application first searches the uploaded resume and finds the most relevant sections.

Those sections are then provided to the AI along with the question.

The AI generates the final answer using that retrieved information.

---

## 3. Complete High-Level Flow

```text
User uploads PDF
        ↓
System reads the PDF
        ↓
Text is extracted
        ↓
Text is divided into smaller chunks
        ↓
Each chunk is converted into a numerical representation
        ↓
Chunks and their numerical representations are stored
        ↓
User asks a question
        ↓
Question is also converted into a numerical representation
        ↓
System finds the chunks most similar to the question
        ↓
Top relevant chunks are selected
        ↓
Relevant chunks + question are sent to the local AI model
        ↓
AI generates the answer
        ↓
Answer is returned with source information
```

---

# 4. Step-by-Step Explanation

## Step 1 — User Uploads a PDF

The user uploads a document such as:

- Resume
- Technical documentation
- Company policy
- Research paper
- Product manual
- Training material

Example:

```text
Krishna_resume.pdf
```

The application accepts the PDF and starts processing it.

---

## Step 2 — Extract Text from the PDF

A PDF is a file format, but the AI system needs the actual text inside it.

The application reads every page and extracts the text.

Example:

```text
Krishna has experience developing backend services using Java,
Spring Boot, Node.js and AWS...
```

At this point, the application has converted the PDF into plain text.

---

## Step 3 — Divide the Text into Smaller Chunks

Sending the complete document every time would be inefficient.

Instead, the extracted text is divided into smaller sections called **chunks**.

For example:

```text
Chunk 1
Personal information and summary

Chunk 2
Technical skills

Chunk 3
Current company experience

Chunk 4
Previous company experience

Chunk 5
Education and certifications
```

The chunks can overlap slightly so that important information is not lost when one topic continues from one chunk into another.

---

## Step 4 — Create Embeddings

The application needs a way to understand the meaning of every chunk.

For this, each chunk is converted into an **embedding**.

An embedding is simply a list of numbers representing the meaning of the text.

For example:

```text
"Experienced in Java and Spring Boot"
```

may internally become something similar to:

```text
[0.12, -0.04, 0.51, 0.08, ...]
```

The user does not need to understand these numbers.

The important idea is:

> Text with similar meaning will usually have embeddings that are close to each other.

For the current local setup, the application uses a Sentence Transformer model to create these embeddings.

This means the embedding generation can run locally without requiring a paid API.

---

## Step 5 — Store the Document Information

The application stores:

- Document information
- Each text chunk
- The embedding for each chunk
- Which document the chunk belongs to
- Which embedding model created it

Example:

```text
Document 1
Krishna_resume.pdf

    Chunk 1
    Chunk 2
    Chunk 3
    Chunk 4
```

If another resume is uploaded:

```text
Document 2
Rahul_resume.pdf

    Chunk 1
    Chunk 2
    Chunk 3
```

Each chunk remains connected to its original document.

---

# 5. What Happens When the User Asks a Question

Suppose the database contains ten resumes.

The user asks:

```text
Who has experience with Spring Boot and AWS?
```

The application does not immediately ask the AI model.

It first performs retrieval.

---

## Step 6 — Convert the Question into an Embedding

The question:

```text
Who has experience with Spring Boot and AWS?
```

is converted into the same type of numerical representation used for the document chunks.

Now both the question and document chunks can be compared based on meaning.

---

## Step 7 — Find the Most Relevant Chunks

The application compares the question with the stored document chunks.

Example:

```text
Krishna Resume - Chunk 3    82% similar
Priya Resume   - Chunk 2    77% similar
Krishna Resume - Chunk 4    74% similar
Rahul Resume   - Chunk 1    68% similar
John Resume    - Chunk 2    61% similar
```

The application then selects only the most relevant chunks.

For example:

```text
Top 3 chunks
```

This step is called **retrieval**.

---

# 6. Searching All Documents vs One Document

The application supports two types of questions.

## Search Across All Documents

Example:

```text
Who has AWS experience?
```

The system searches chunks from every uploaded document.

This is useful when comparing information across multiple documents.

Example:

```text
10 resumes
    ↓
Search all resume chunks
    ↓
Return the most relevant results
```

---

## Search Within One Document

The user can also select one specific document.

Example:

```text
Document:
Krishna_resume.pdf

Question:
What backend experience does this candidate have?
```

The application then searches only the chunks belonging to that document.

Example:

```text
Krishna_resume.pdf
        ↓
Only Krishna's chunks
        ↓
Find relevant chunks
```

This prevents information from another document from being mixed into the answer.

---

# 7. Sending the Retrieved Information to the AI

After retrieving the most relevant chunks, the application creates a context for the AI model.

For example:

```text
Context:

Krishna worked on backend services using Java and Spring Boot.
He also worked with AWS services and Node.js.

Question:

What backend technologies does Krishna have experience with?
```

This context is then sent to the local AI model.

---

# 8. Local AI Model Generates the Answer

The project uses a local language model through Ollama.

The AI is instructed to answer using only the retrieved document content.

Example answer:

```text
Krishna has backend development experience with Java,
Spring Boot, Node.js and AWS-based services.
```

If the retrieved document content does not contain the requested information, the model is instructed to say that the information could not be found instead of inventing an answer.

---

# 9. Return Sources Along With the Answer

The application also keeps track of where the information came from.

Example response:

```text
Answer:

Krishna has experience with Java, Spring Boot, Node.js and AWS.

Sources:

Krishna_resume.pdf
Chunk 2
Chunk 3
```

This makes the answer more trustworthy because the user can understand which document sections were used.

---

# 10. Why We Do Not Send the Entire PDF to the AI

Suppose there are:

```text
100 PDFs
```

Sending all 100 PDFs to the AI for every question would be:

- Slow
- Expensive when using paid APIs
- Difficult for the model to process
- More likely to introduce irrelevant information

Instead, RAG does:

```text
100 PDFs
   ↓
Search
   ↓
Find only 3-5 relevant chunks
   ↓
Send those chunks to the AI
```

This is much more efficient.

---

# 11. Example End-to-End Scenario

Assume three resumes have been uploaded:

```text
1. Krishna_resume.pdf
2. Rahul_resume.pdf
3. Priya_resume.pdf
```

The system has already processed and stored their chunks.

The user asks:

```text
Which candidate has experience with AWS?
```

The flow is:

```text
Question
    ↓
Understand the meaning of the question
    ↓
Search all stored resume chunks
    ↓
Retrieve the most relevant chunks
    ↓
Krishna chunk → AWS experience
Priya chunk   → AWS experience
Rahul chunk   → no strong match
    ↓
Send relevant chunks to local AI
    ↓
Generate final answer
```

Possible answer:

```text
Based on the uploaded resumes, Krishna and Priya have relevant
AWS experience. Krishna's resume mentions backend services using
AWS, while Priya's resume mentions cloud deployment experience.
```

The response can also include the source documents.

---

# 12. Main Components of the Project

From a non-technical perspective, the system has five major parts.

```text
1. Document Reader
       ↓
Reads uploaded PDFs

2. Document Processor
       ↓
Breaks documents into smaller sections

3. Meaning Generator
       ↓
Converts text into embeddings

4. Knowledge Store
       ↓
Stores documents, chunks and embeddings

5. AI Answer Generator
       ↓
Uses retrieved information to answer questions
```

Together, these components form the RAG application.

---

# 13. Why the Project Runs Locally

The current version is designed to run mostly on the developer's computer.

Local components are used for:

- Document processing
- Embedding generation
- Database storage
- Similarity search
- AI answer generation

This allows the project to work without depending on a paid AI API.

In the future, the same architecture can optionally use cloud AI providers such as OpenAI.

---

# 14. Local vs OpenAI Embeddings

The application is designed so the embedding provider can be changed through configuration.

Conceptually:

```text
Configuration says LOCAL
        ↓
Use Sentence Transformers

Configuration says OPENAI
        ↓
Use OpenAI Embeddings API
```

This means the rest of the application does not need to be redesigned when switching providers.

---

# 15. What RAG Actually Adds to the AI

A useful way to remember it is:

```text
Normal LLM

Question
   ↓
LLM
   ↓
Answer
```

RAG:

```text
Question
   ↓
Retrieve relevant private information
   ↓
Question + retrieved information
   ↓
LLM
   ↓
Grounded answer
```

The **Retrieval** part gives the AI access to information that was not originally part of the model.

The **Generation** part converts that retrieved information into a natural-language answer.

That is why it is called:

**Retrieval-Augmented Generation.**

---

# 16. Interview Explanation — 30 Seconds

A concise explanation:

> I built a local RAG-based document assistant where users can upload PDFs and ask questions about them. During ingestion, the application extracts the document text, divides it into chunks, creates embeddings for those chunks and stores them in PostgreSQL using pgvector. When a user asks a question, I create an embedding for the question and perform semantic similarity search to retrieve the most relevant chunks. Those chunks are then passed as context to a locally running LLM through Ollama, which generates the final answer. The system can search across all uploaded documents or restrict retrieval to a specific document.

---

# 17. Interview Explanation — Simple Version

If the interviewer asks:

**“What does your project do?”**

You can explain:

> It is an AI document assistant built using RAG. A user uploads documents, and the system prepares and stores them in a searchable format. When the user asks a question, instead of sending every document to the language model, the application first retrieves only the sections that are most relevant to the question. Those sections are passed to the LLM as context, and the LLM generates an answer based on that information.

---

# 18. Interview Explanation — Why RAG?

If asked:

**“Why did you use RAG?”**

You can say:

> I used RAG because the language model does not automatically know the content of documents uploaded by the user. RAG allows the application to retrieve relevant information from those documents at query time and provide it to the LLM. It also avoids sending the entire document collection to the model for every question.

---

# 19. Interview Explanation — Why Embeddings?

If asked:

**“Why do you need embeddings?”**

You can say:

> Embeddings allow the system to compare text based on meaning rather than only exact keywords. The document chunks and the user's question are converted into vectors, and the application searches for the chunks whose vectors are closest to the question vector.

---

# 20. Interview Explanation — Why a Vector Database?

If asked:

**“Why use pgvector?”**

You can say:

> The application needs to store document embeddings and quickly search for vectors that are similar to the user's question. pgvector adds vector storage and similarity-search capabilities to PostgreSQL, so I can keep the document data and vector data in the same database.

---

# 21. Current Project Capabilities

The current application supports:

- Uploading PDF documents
- Extracting document text
- Splitting documents into chunks
- Creating embeddings locally
- Storing embeddings in PostgreSQL
- Maintaining separate document IDs
- Searching across all documents
- Searching within one selected document
- Semantic similarity search
- Retrieving Top-K relevant chunks
- Running an LLM locally
- Generating answers using retrieved context
- Returning document source information
- Optional future OpenAI integration

---

# 22. One-Line Project Summary

> **A local RAG-based document intelligence application that retrieves semantically relevant information from uploaded PDFs and uses a local LLM to generate grounded answers with source references.**
