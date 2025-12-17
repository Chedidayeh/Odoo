# Academy Full - Odoo Gemini Chatbot Module

A comprehensive educational management system built as an Odoo 18 module, integrating Google's Gemini AI as an intelligent chatbot assistant for academic institutions.

## 📋 Project Overview

**Academy Full** is an Odoo module designed for complete academy/educational institution management, featuring:

- **Student Management**: Track student information, enrollment, and academic records
- **Course Management**: Organize and schedule courses with capacity planning
- **Professor Management**: Manage faculty information and course assignments
- **Classroom Management**: Track classroom resources and capacity
- **AI-Powered Chatbot**: Integrated Google Gemini chatbot for student support and inquiries


## 🏗️ Project Structure

```
odoo-docker/
├── docker-compose.yml              # Docker Compose configuration
├── Dockerfile                       # Odoo 18 image with Gemini dependencies
├── requirements.txt                 # Python dependencies
└── addons/
    └── academy_full/
        ├── __init__.py              # Module initialization
        ├── __manifest__.py          # Module metadata and dependencies
        ├── controllers/
        │   ├── __init__.py
        │   └── gemini_controller.py # REST API endpoints for chatbot
        ├── models/
        │   ├── __init__.py
        │   ├── student.py           # Student model
        │   ├── course.py            # Course model with capacity validation
        │   ├── professor.py         # Professor model with availability
        │   ├── classroom.py         # Classroom model
        │   └── gemini_chatbot.py    # Gemini chatbot models
        ├── services/
        │   ├── __init__.py
        │   └── gemini_service.py    # Service for Gemini API integration
        ├── security/
        │   ├── ir.model.access.csv  # Access control rules
        │   └── ir.model.access.csv.DISABLED
        ├── data/
        │   └── chatbot_data.xml     # Initial chatbot configuration
        ├── views/
        │   ├── student_views.xml
        │   ├── course_views.xml
        │   ├── professor_views.xml
        │   ├── classroom_views.xml
        │   ├── gemini_chatbot_views.xml
        │   └── menu.xml
        ├── static/
        │   └── html/
        │       └── gemini_widget.html
        └── __pycache__/
```

## 🔧 Technical Stack

- **Platform**: Odoo 18
- **Database**: PostgreSQL 15
- **Container**: Docker & Docker Compose
- **AI Integration**: Google Gemini API (google-generativeai>=0.4.0)
- **Language**: Python, XML (Odoo views), HTML/JavaScript
- **Framework Dependencies**: im_livechat (for live chat integration)

## 📦 Installation & Setup

### Prerequisites

- Docker and Docker Compose installed
- Google Gemini API key ([get one here](https://makersuite.google.com/app/apikey))

### Steps

1. **Clone/Setup the Project**
   ```bash
   cd odoo-docker
   ```

2. **Build and Start Containers**
   ```bash
   docker-compose up -d
   ```
   This will:
   - Build the Odoo image with Gemini dependencies
   - Start PostgreSQL database container
   - Start Odoo container with the academy_full module

3. **Access Odoo Interface**
   - Open browser and navigate to: `http://localhost:8069`
   - Default credentials: `admin` / `admin` (configure as needed)

4. **Install the Module**
   - Go to Apps menu
   - Search for "Academy Full"
   - Click Install

5. **Configure Gemini Chatbot**
   - Navigate to: Settings → Academy Full → Gemini Chatbot Configuration
   - Add your Google Gemini API key
   - Select the Gemini model (1.5 Flash, 1.5 Pro, or Pro)
   - Customize system prompt and parameters
   - Save and test connection

## 🎓 Core Models & Features

### 1. **Academy Student** (`academy.student`)
Manages student information and enrollment.

**Fields:**
- `name` (Char, required): Full name
- `age` (Integer): Student age
- `email` (Char): Contact email
- `biography` (Text): Student biography
- `country_id` (Many2one): Country of residence
- `course_ids` (Many2many): Enrolled courses

### 2. **Academy Course** (`academy.course`)
Organizes courses with professors and students.

**Fields:**
- `name` (Char, required): Course name
- `description` (Text): Course description
- `start_date` (Date): Course start date
- `end_date` (Date): Course end date
- `professor_id` (Many2one): Assigned professor
- `student_ids` (Many2many): Enrolled students
- `classroom_ids` (One2many): Associated classrooms

**Validation:**
- Enforces classroom capacity constraints
- Ensures total classroom capacity ≥ number of enrolled students
- Raises `ValidationError` if constraint violated

### 3. **Academy Professor** (`academy.professor`)
Manages faculty information and availability.

**Fields:**
- `name` (Char, required): Professor name
- `email` (Char): Contact email
- `course_ids` (One2many): Taught courses
- `is_available` (Boolean, computed): Availability status
  - Automatically computed based on active course schedules

### 4. **Academy Classroom** (`academy.classroom`)
Tracks classroom resources and capacity.

**Fields:**
- `name` (Char, required): Classroom identifier
- `capacity` (Integer): Student capacity (default: 30)
- `location` (Char): Physical location
- `course_id` (Many2one): Associated course
- `has_projector` (Boolean): Equipment availability

### 5. **Gemini Chatbot** (`gemini.chatbot`)
Central configuration for AI chatbot functionality.

**Fields:**
- `name` (Char): Chatbot identifier
- `api_key` (Char): Google Gemini API key
- `model_name` (Selection): Gemini model choice
  - gemini-1.5-pro
  - gemini-1.5-flash (recommended)
  - gemini-pro
- `system_prompt` (Text): Behavioral instructions for chatbot
- `temperature` (Float): Creativity level (0-1)
- `max_tokens` (Integer): Maximum response length
- `active` (Boolean): Enable/disable chatbot
- `conversation_ids` (One2many): All conversations
- `total_conversations` (Integer, computed): Conversation count

**Methods:**
- `test_connection()`: Verify API connectivity and configuration

### 6. **Gemini Conversation** (`gemini.conversation`)
Tracks individual user conversations with the chatbot.

**Fields:**
- `title` (Char, computed): Conversation title
- `chatbot_id` (Many2one): Associated chatbot
- `student_id` (Many2one): Student reference
- `user_id` (Many2one): Odoo user
- `message_ids` (One2many): Message history
- `message_count` (Integer, computed): Message count
- `created_date` (Datetime): Creation timestamp
- `updated_date` (Datetime): Last update timestamp
- `status` (Selection): 'active', 'archived', or 'closed'
- `last_message` (Text, computed): Most recent message

### 7. **Gemini Message** (`gemini.message`)
Individual messages within conversations.

Stores user and assistant messages with metadata for conversation tracking.

## 🤖 Gemini Service Integration

### GeminiService Class
Located in: [services/gemini_service.py](addons/academy_full/services/gemini_service.py)

**Responsibilities:**
- Initialize Gemini API connection with chatbot configuration
- Manage message sending and conversation history
- Handle response processing and error handling
- Track response time and token usage

**Key Methods:**

#### `send_message(message_content, conversation_history=None)`
Sends a message to Gemini and retrieves a response.

**Parameters:**
- `message_content` (str): User message
- `conversation_history` (list): Previous messages with roles

**Returns:**
```python
{
    'success': bool,
    'response': str,           # Gemini's response
    'tokens_used': int,        # Token usage
    'response_time': float,    # Seconds
    'error': str              # Error message if failed
}
```


## 🔄 Data Management

### Chatbot Data
Initial configuration template provided in [data/chatbot_data.xml](addons/academy_full/data/chatbot_data.xml)

### Database Models
All data persists in PostgreSQL with Odoo ORM management

