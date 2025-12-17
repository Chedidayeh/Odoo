# Academy Full - Odoo Gemini Chatbot Module

A comprehensive educational management system built as an Odoo 18 module, integrating Google's Gemini AI as an intelligent chatbot assistant for academic institutions.

## 📋 Project Overview

**Academy Full** is an Odoo module designed for complete academy/educational institution management, featuring:

- **Student Management**: Track student information, enrollment, and academic records
- **Course Management**: Organize and schedule courses with capacity planning
- **Professor Management**: Manage faculty information and course assignments
- **Classroom Management**: Track classroom resources and capacity
- **AI-Powered Chatbot**: Integrated Google Gemini chatbot for student support and inquiries

**Author**: ISIMS 2025/2026  
**License**: LGPL-3  
**Version**: 1.0  
**Category**: Education  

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

**Example Usage:**
```python
from academy_full.services.gemini_service import GeminiService

chatbot = self.env['gemini.chatbot'].search([], limit=1)
service = GeminiService(chatbot)

result = service.send_message(
    "What courses are available?",
    conversation_history=[
        {'role': 'user', 'content': 'Hello'},
        {'role': 'assistant', 'content': 'Hello! How can I help?'}
    ]
)

if result['success']:
    print(result['response'])
```

#### `test_connection()`
Validates API key and model configuration.

## 🔌 REST API Endpoints

### Send Message to Chatbot
**Endpoint**: `/gemini/send_message`  
**Method**: POST  
**Authentication**: User login required  
**Content-Type**: application/json

**Request Body:**
```json
{
    "message": "What is the schedule for Biology 101?",
    "conversation_id": 123  // Optional
}
```

**Response (Success):**
```json
{
    "success": true,
    "conversation_id": 123,
    "message": "Biology 101 is scheduled for Monday to Friday from 9 AM to 11 AM.",
    "response_time": 1.234
}
```

**Response (Error):**
```json
{
    "success": false,
    "error": "Aucun chatbot configuré",
    "conversation_id": null
}
```

## 🔐 Security & Access Control

Access control rules defined in [security/ir.model.access.csv](addons/academy_full/security/ir.model.access.csv):

- Models are protected by role-based access control
- Users must have appropriate Odoo group permissions
- API endpoints require user authentication

## 🌐 User Interface

### Views Available

1. **Student Views** - List and form views for student management
2. **Course Views** - Course scheduling and enrollment
3. **Professor Views** - Faculty information and course assignments
4. **Classroom Views** - Room resource management
5. **Gemini Chatbot Views** - Chatbot configuration interface
6. **Widget** - HTML-based chatbot interface for students

### Gemini Widget (`static/html/gemini_widget.html`)
Interactive widget embedding the chatbot in the Odoo interface for easy student access.

## 📊 System Prompt Configuration

The default system prompt guides the chatbot to:
- Answer academic inquiries
- Assist with course registration
- Provide professor information
- Share classroom details
- Maintain professional, helpful tone
- Respond in French

**Customize** the prompt in the chatbot settings for specific use cases.

## 🚀 Usage Examples

### Creating a New Course
1. Navigate to: Courses → Create
2. Fill in course details (name, dates, professor)
3. Add classrooms with capacity information
4. Enroll students (system validates capacity)
5. Save

### Student-Chatbot Interaction
1. Access chatbot widget in Odoo interface
2. Ask: "What courses are available for next semester?"
3. Chatbot retrieves course data and provides informed response
4. Conversation history is maintained for context

### Configuration
1. Go to: Settings → Academy Full → Gemini Configuration
2. Enter API key from Google Cloud Console
3. Select preferred Gemini model
4. Test connection to verify setup
5. Deploy for student use

## 🐳 Docker Management

### Build Custom Image
```bash
docker-compose build
```

### Start Services
```bash
docker-compose up -d
```

### Stop Services
```bash
docker-compose down
```

### View Logs
```bash
docker-compose logs -f odoo-gemini
docker-compose logs -f db
```

### Install Dependencies in Running Container
```bash
docker exec -it odoo-gemini pip install google-generativeai
```

## 📋 Dependencies

### Python Packages
- `google-generativeai>=0.4.0` - Gemini API SDK

### Odoo Modules
- `base` - Odoo core functionality
- `im_livechat` - Live chat integration

## 🔄 Data Management

### Chatbot Data
Initial configuration template provided in [data/chatbot_data.xml](addons/academy_full/data/chatbot_data.xml)

### Database Models
All data persists in PostgreSQL with Odoo ORM management

## 🐛 Troubleshooting

### Issue: "Aucun chatbot configuré" (No chatbot configured)
**Solution**: Navigate to settings and create a Gemini Chatbot configuration record with valid API key.

### Issue: API Connection Failed
**Solution**:
- Verify API key validity
- Check internet connection
- Ensure rate limits haven't been exceeded
- Confirm model name is correct

### Issue: Chatbot Responses Slow
**Solution**:
- Switch to faster model (gemini-1.5-flash)
- Reduce max_tokens
- Lower temperature value
- Check network latency

### Issue: Container Won't Start
**Solution**:
```bash
docker-compose down -v
docker-compose up --build
```

## 📈 Performance Optimization

- Use `gemini-1.5-flash` for faster responses
- Limit conversation history sent to API
- Cache common responses
- Implement conversation pagination
- Monitor API rate limits

## 🔮 Future Enhancements

- Multi-language support
- Advanced analytics dashboard
- Student performance tracking
- Integration with external services
- Mobile application
- Real-time notifications
- Voice chat capability
- Custom training data for chatbot

## 📞 Support & Documentation

- **Odoo Documentation**: https://www.odoo.com/documentation/
- **Gemini API Docs**: https://ai.google.dev/tutorials/python_quickstart
- **PostgreSQL Docs**: https://www.postgresql.org/docs/

## 📝 License

LGPL-3 License - See LICENSE file for details

---

**Last Updated**: December 2025  
**Maintained By**: ISIMS Development Team
