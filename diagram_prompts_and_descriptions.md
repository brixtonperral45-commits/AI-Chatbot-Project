# AI-Powered School Information Chatbot - Diagram Prompts and Descriptions

## Figure 1: Conceptual Framework

**AI Prompt for Diagram Generation:**
```
Create a conceptual framework diagram for an AI-powered school information chatbot using Retrieval-Augmented Generation. The diagram should show three main layers: Input Layer (User Queries from Students, Parents, Staff), Processing Layer (RAG Pipeline with Document Retrieval, Vector Database, LLM), and Output Layer (Context-Aware Responses). Show bidirectional arrows between layers and include feedback loop from users to knowledge base. Use professional academic style with blue and gray color scheme.
```

**Description:**
Figure 1 presents the conceptual framework of the AI-powered school information chatbot using Retrieval-Augmented Generation (RAG). The framework illustrates three interconnected layers: the Input Layer where students, parents, and staff submit queries; the Processing Layer containing the RAG pipeline with document retrieval, vector database (ChromaDB), and large language model (Llama 3 8B); and the Output Layer delivering context-aware responses. Bidirectional arrows represent information flow, while a feedback loop ensures continuous improvement of the knowledge base.

---

## Figure 2: Software Design

**AI Prompt for Diagram Generation:**
```
Design a software architecture diagram showing six interconnected modules: User Interface Module (chat window), Question Processing Module (text preprocessing), Retrieval Module (RAG with embedding generation), Vector Database Module (ChromaDB), Generator Module (Llama 3 8B), and Response Formatter Module. Show data flow between modules with arrows. Include fallback mechanism path. Use modern software architecture style with distinct colors for each module.
```

**Description:**
Figure 2 illustrates the software design of the AI-powered school information chatbot, composed of six interconnected modules. The User Interface Module provides the chat interface for users, which connects to the Question Processing Module for text normalization. The processed query flows to the Retrieval Module, which generates embeddings and searches the Vector Database Module (ChromaDB) for relevant document chunks. Retrieved content and the original query are sent to the Generator Module (Llama 3 8B) for response generation, then to the Response Formatter Module before returning to the user. A fallback mechanism handles cases where no relevant information is found.

---

## Figure 3: System Architecture

**AI Prompt for Diagram Generation:**
```
Create a client-server architecture diagram. Show client side (web browser) connecting to server side. Server side should contain: Django Application Server, SQLite Database, ChromaDB Vector Database, and Ollama LLM Server. Show firewall between client and server. Include data flow arrows showing request-response cycle. Use professional network diagram style.
```

**Description:**
Figure 3 depicts the client-server system architecture of the AI-powered school information chatbot. The client side consists of web browsers accessing the chat interface through the internet and firewall. The server side hosts the Django Application Server that manages user requests, SQLite Database for user accounts and chat history, ChromaDB Vector Database for document embeddings, and Ollama LLM Server running Llama 3 8B. The architecture shows the request-response cycle where user queries flow through the retrieval pipeline and return as generated responses.

---

## Figure 4: Technicality of the Project

**AI Prompt for Diagram Generation:**
```
Create a technical flow diagram showing the RAG process: User Query -> Embedding Generation -> Vector Similarity Search -> Document Retrieval -> Context Assembly -> LLM Generation -> Response. Include decision diamond for similarity threshold check. Show fallback path if no relevant documents found. Use technical diagram style with clear process flow.
```

**Description:**
Figure 4 illustrates the technical implementation of the Retrieval-Augmented Generation process. The flow begins with user query input, followed by embedding generation using Sentence Transformers. The query embedding undergoes vector similarity search in ChromaDB to retrieve relevant document chunks. A decision point checks if the similarity score meets the threshold; if not, a fallback response is generated. If relevant documents are found, they are assembled with the query and sent to the LLM for response generation, which is then returned to the user.

---

## Figure 5: Context Flow Diagram

**AI Prompt for Diagram Generation:**
```
Design a context diagram showing the chatbot system in the center. Surround it with external entities: Students, Parents, Teachers, Staff (all as "Users"), Admin, and Knowledge Base. Show arrows indicating interactions: Users send queries to chatbot and receive responses; Admin manages documents/feedback; Knowledge Base provides information to chatbot. Use context diagram notation style.
```

**Description:**
Figure 5 presents the context flow diagram showing the AI chatbot system's interaction with external entities. The chatbot system sits at the center, connecting to Users (students, parents, teachers, staff) who send queries and receive responses. The Admin entity manages documents, FAQs, and feedback through the admin interface. The Knowledge Base provides school documents and information for the RAG pipeline. Arrows indicate data flow directions, demonstrating the system's role as an information intermediary between users and school knowledge sources.

---

## Figure 6: Existing Process Flow

**AI Prompt for Diagram Generation:**
```
Create a flowchart showing the current manual process: User has question -> Goes to school office/calls -> Staff receives query -> Staff manually searches documents -> Staff provides answer -> Process repeats for each question. Use flowchart symbols with delays and manual steps highlighted. Use red color for inefficiencies.
```

**Description:**
Figure 6 illustrates the existing manual process for handling school inquiries. The flow begins when a user has a question, requiring them to physically visit the school office or make a phone call. A staff member receives the query and manually searches through documents to find the answer. After providing the response, the process must repeat from the beginning for each new question, even for identical queries. The diagram highlights inefficiencies in red, showing delays, repetitive tasks, and time-consuming manual document searches.

---

## Figure 7: Proposed Process Flow

**AI Prompt for Diagram Generation:**
```
Design an improved process flowchart: User asks question through chat interface -> System processes query using RAG -> Retrieves relevant information -> Generates AI response -> User receives immediate answer. Show 24/7 availability and instant response. Use green color for improvements. Compare speed with old process.
```

**Description:**
Figure 7 demonstrates the proposed automated process using the AI chatbot. Users submit questions through the chat interface, which are instantly processed by the RAG system. The system retrieves relevant information from the knowledge base and generates context-aware responses using the LLM. Users receive immediate answers 24/7 without staff intervention. The flowchart uses green to highlight improvements, showing significant time savings, consistent responses, and elimination of repetitive manual tasks compared to the existing process.

---

## Figure 8: System Design

**AI Prompt for Diagram Generation:**
```
Create a comprehensive system design diagram showing all components: Frontend (HTML/CSS/JS), Backend (Django), AI Module (RAG Pipeline), Databases (SQLite + ChromaDB), and Admin Panel. Show interconnections and data flow between all components. Include external interfaces for document upload and user access. Use system design notation.
```

**Description:**
Figure 8 presents the overall system design showing all major components and their interconnections. The Frontend component (HTML5, CSS3, JavaScript, Bootstrap) provides the user interface and connects to the Django Backend via REST API. The Backend manages user authentication, request routing, and database operations with SQLite. The AI Module implements the RAG pipeline, connecting to ChromaDB for document retrieval and Ollama for LLM generation. The Admin Panel allows authorized personnel to manage documents, FAQs, and user accounts. All components work together to provide seamless chatbot functionality.

---

## Figure 9: System Flowchart

**AI Prompt for Diagram Generation:**
```
Create a detailed system flowchart with start and end points. Include: User input validation -> Query processing -> Embedding generation -> Vector search -> Similarity threshold check (decision diamond) -> Document retrieval -> LLM prompt construction -> Response generation -> Response formatting -> Display to user. Include error handling paths. Use standard flowchart symbols.
```

**Description:**
Figure 9 illustrates the detailed system flowchart of the chatbot operation. The process starts with user input validation, followed by query processing and embedding generation. A vector similarity search retrieves relevant documents, with a decision point checking if the similarity threshold is met. If not, the system provides a fallback response. If relevant documents are found, they are combined with the query in a structured prompt for the LLM, which generates a response that is formatted and displayed to the user. Error handling paths ensure graceful handling of exceptions throughout the process.

---

## Figure 9 (continued): Use Case Diagram

**AI Prompt for Diagram Generation:**
```
Design a UML use case diagram with two actors: Admin and User. Admin use cases: Manage Documents, Manage FAQs, Manage Users, View Feedback, Generate Reports. User use cases: Ask Question, View Chat History, Provide Feedback. Include "Login" as extending use case. Show system boundary rectangle. Use UML notation.
```

**Description:**
The Use Case Diagram shows system interactions from two actor perspectives. The User actor can Ask Questions, View Chat History, and Provide Feedback. The Admin actor has extended capabilities including Manage Documents, Manage FAQs, Manage User Accounts, View Feedback, and Generate Reports. Both actors must Login to access the system. The diagram clearly defines system boundaries and shows all major functionalities available to each user type, demonstrating the comprehensive nature of the chatbot system.

---

## Figure 10: Infrastructure

**AI Prompt for Diagram Generation:**
```
Create a network infrastructure diagram. Show: Internet -> Firewall -> School Network. Inside network: Application Server (Django), Database Server (SQLite), Vector Database Server (ChromaDB), LLM Server (Ollama). Show user devices (laptops, phones, tablets) connecting through internet. Include knowledge base storage. Use network diagram symbols.
```

**Description:**
Figure 10 depicts the infrastructure design of the AI-powered school information chatbot. User devices (desktops, laptops, mobile phones) connect through the internet and firewall to the school network. Within the network, the Application Server runs Django and handles user requests. The Database Server hosts SQLite for user data and chat history, while the Vector Database Server runs ChromaDB for document embeddings. The LLM Server runs Ollama with Llama 3 8B for response generation. Knowledge base storage contains school documents that are processed and indexed into the vector database. This infrastructure ensures secure, efficient, and scalable operation of the chatbot system.

---

## Implementation Notes:

### Current Implementation Alignment:
- All diagrams align with your existing Django + RAG implementation
- Technology stack matches (Django, ChromaDB, Ollama, Llama 3 8B)
- Database structure matches (SQLite for user data, ChromaDB for vectors)
- Frontend technologies match (HTML5, CSS3, JavaScript, Bootstrap)

### Recommended Tools for Creating Diagrams:
1. **Lucidchart** - Professional diagrams with templates
2. **Draw.io** - Free web-based diagramming tool
3. **Microsoft Visio** - Industry standard
4. **PlantUML** - Code-based diagram generation
5. **Mermaid.js** - Markdown-based diagrams

### Color Scheme Recommendations:
- **Primary**: Blue (#0066CC) for main components
- **Secondary**: Gray (#666666) for supporting elements
- **Success**: Green (#28A745) for improvements
- **Warning**: Red (#DC3545) for problems/inefficiencies
- **Neutral**: Light blue (#E3F2FD) for backgrounds

These descriptions and prompts will create professional, accurate diagrams that perfectly align with your capstone project and current implementation.
