#### **1\. API Required from the Backend Team: Vector Store Service**

#### To align with our architecture, where the backend manages the primary data store, the AI Core requires a service that can store and retrieve vector embeddings. I will handle the PDF processing and vector creation; I need the backend to provide an API that acts as a simple storage and search layer.

#### **The service must expose two API endpoints:**

#### **Endpoint \#1: Upsert Vectors**

* #### **Purpose:** To add a client's knowledge base (as vectors) to the database.

* #### **Method: POST /vectors/upsert**

* #### **Input (JSON):** An object containing a client\_id and a list of vectors. Each vector object will include a unique ID, the numerical vector embedding, and metadata (including the original text).

#### **Endpoint \#2: Query Vectors**

* #### **Purpose:** To find the most relevant information based on a user's question.

* #### **Method: POST /vectors/query**

* #### **Input (JSON):** An object containing the client\_id to search within, and the query\_vector representing the user's question.

* **Required Output (JSON):** A list of the top matching results, each containing the original text.


