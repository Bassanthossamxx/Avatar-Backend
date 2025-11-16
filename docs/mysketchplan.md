#  Avatar – Backend & AI Flow (Organized Notes)

## 1. Dashboard

### **Login as Superuser**

* Superuser logs in using **email + password**.
* Access to full dashboard and business management.

---

## 2. Add New Business (Client)

When the superuser creates a new business:

### **Business Details**

* Business legal data
* Business type
* Website / domain
* Plan assignment
* Accepted file types for AI processing

### **Dynamic Questions**

* Admin can create questions in Django Admin.
* These questions appear in the business knowledge setup.
* Bi-lingual support (Arabic / English).

### **Admin Account for Business**

* Assign main admin
* Admin details:

    * Name
    * Email
    * Password
    * Role (Owner / Admin / Support)
    * Preferred language (AR / EN)

---

## 3. Add More Admins

* System checks **how many admin accounts are allowed** based on the plan.
* Superuser or business owner can:

    * Generate accounts automatically (e.g. [admin1@company.com](mailto:admin1@company.com) …)
    * OR manually enter each admin.
* Validation: cannot exceed **max_admins**.

---

## 4. Plans

* Multiple plans exist (Free / Starter / Pro / Enterprise).
* Plans affect:

    * Admin count
    * Vector storage
    * Document limit
    * AI features available
* Plans can be updated later.

---

## 5. Admin App Login

Business admins log in using:

* Email
* Password

System returns:

* **Session Token**
* **Device restrictions**: Only one active device per admin.

---

# Knowledge Upload Flow

## 6. Upload Process

When a business admin uploads knowledge:

### **Inputs**

* Files (PDF, DOCX, TXT, etc.)
* Answers to dynamic questions

### **Process**

* File is uploaded under the specific **business ID**.
* Backend provides an endpoint to retrieve:

    * All files uploaded
    * All dynamic data for that business

### **Questions**

* Defined in Django Admin
* Admin can update or add new ones anytime
* Frontend fetches via API

---

#  Vector DB Layer (Backend Storage)

## 7. Vector Database Actions

Backend provides two endpoints for the AI Core:

### **Insert (Upsert)**

* Endpoint: `/vectors/upsert`
* AI sends:

    * business_id
    * vectors (embedding + metadata + text)

### **Search**

* Endpoint: `/vectors/query`
* AI sends:

    * business_id
    * query_vector
* Backend returns:

    * most relevant text chunks (from metadata)

Backend manages:

* Storing vectors
* Similarity search
* Isolation per business

---

# Analysis (Future Feature)

## 8. Analysis Module (Later Expansion)

* AI-driven analytics on:

    * Business documents
    * Conversations
    * Knowledge sources
* Stored in an **analysis table**

---

# Notification System

## 9. Notifications

Contains:

* Title
* Description
* Date
* Metadata
* Read/unread state

Triggered by:

* File upload
* Plan updates
* New admins
* AI processing results

---

#  Database Summary

## 10. Final Required Tables

* **Superuser**
* **Businesses + Plans**
* **Business Admin Accounts**
* **Knowledge Base (Documents)**
* **Vector Storage Layer**
* **Notifications**
* **Analysis (future)**
* **Dynamic Questions & Answers**
* **Sessions (one-device system)**

---