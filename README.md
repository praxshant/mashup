# 🎵 Program 1 & Program 2 – Mashup Generator System

## 👨‍💻 Student Submission  
This repository contains the implementation of:

- **Program 1** – Local Mashup Generator (CLI based)
- **Program 2** – Web-based Mashup Generator (Deployed Web Service)

The system creates a mashup by cutting the first **Y seconds** from **N audio files**, merging them into a single MP3, and delivering the result via email.

---

# 🚀 Program 2 – Live Web Service

🔗 **Deployed Web Application:**  
https://program2.onrender.com

Users can access the web interface, upload MP3 files (or a ZIP containing MP3s), provide parameters, and receive the mashup result via email.

---

# 🧠 Methodology

## 1️⃣ System Architecture

The project follows a modular pipeline:

1. **Input Validation**
   - Singer name validation
   - N > 10
   - Y > 20 seconds
   - Email format validation (Regex)

2. **File Handling**
   - Accepts multiple MP3 uploads OR ZIP file
   - Extracts and normalizes filenames
   - Stores files in working directory

3. **Audio Processing**
   - Uses **FFmpeg**
   - Cuts first Y seconds from each of N audio files
   - Ensures consistent bitrate (192 kbps)
   - Creates temporary clips

4. **Merging**
   - Uses FFmpeg concat demuxer
   - Fast merging without heavy memory usage
   - Produces final `mashup.mp3`

5. **Packaging**
   - Zips the output file
   - Generates `mashup_result.zip`

6. **Email Delivery**
   - Uses SMTP
   - Sends ZIP file as attachment
   - Includes metadata (Singer, N, Y)

---

# 🛠 Technologies Used

- Python 3.11
- FastAPI
- Uvicorn
- FFmpeg
- Docker
- Render (Cloud Deployment)
- SMTP (Email integration)

---

# 📂 Project Structure

program2/
│

├── app.py

├── requirements.txt

├── Dockerfile

├── .gitignore

└── work/

├── jobs/

├── clips/

└── mashup_core.py


---

# ⚙️ Program 1 – Local Execution

Program 1 runs locally via command line.

### Steps:
1. Enter Singer Name
2. Enter Number of Videos (>10)
3. Enter Duration Y (>20 sec)
4. Provide Email ID
5. System processes and sends mashup via email

---

# 🌐 Program 2 – Web Execution

Program 2 is deployed as a web service.

### Steps:
1. Open: https://program2.onrender.com
2. Fill:
   - Singer Name
   - Number of Videos (>10)
   - Duration (>20 sec)
   - Email
3. Upload:
   - Multiple MP3 files OR
   - ZIP containing MP3 files
4. Click Submit
5. Receive mashup via email

---

# 📌 Deployment Details

The application is deployed on **Render** using Docker.

- Runtime: Python 3.11
- Web Server: Uvicorn
- Port: 10000
- Environment Variables:
  - SMTP_HOST
  - SMTP_PORT
  - SMTP_USER
  - SMTP_PASS
  - FROM_EMAIL

---

# ⚠️ Known Issue (YouTube Bot Restriction)

Originally, the system attempted automatic downloading of audio from YouTube using `yt-dlp`.  

However, during cloud deployment, YouTube enforced:

> "Sign in to confirm you're not a bot"

This is caused by:
- Datacenter IP blocking
- Anti-bot rate limiting
- CAPTCHA enforcement on cloud environments

### Resolution Adopted:
To ensure reliable deployment and academic submission:
- The system was redesigned to accept user-uploaded MP3 files.
- This removes dependency on external scraping.
- Ensures stable cloud deployment.

---

# 📊 Academic Considerations

This project demonstrates:

- Web service deployment
- REST-based architecture
- Audio signal handling via FFmpeg
- Server-side file processing
- Secure email automation
- Input validation and error handling
- Cloud deployment best practices

---

# 🔐 Security Measures

- Email validation using regex
- Input constraints for N and Y
- Controlled file types (MP3 / ZIP only)
- Clean working directory for each run
- Environment variable-based credential handling

---

# 📈 Performance Optimization

- FFmpeg concat demuxer used for fast merging
- Avoided heavy in-memory audio merging
- Docker image optimized with slim Python base
- Single worker process for controlled resource usage

---

# 🧪 Testing

The system was tested for:

- Invalid email inputs
- Insufficient MP3 uploads
- Edge case: exactly N files
- Deployment stability
- SMTP failure handling
- Cloud container restarts

---

# 🎯 Conclusion

The Mashup Generator system successfully implements:

- Local CLI processing (Program 1)
- Cloud-based Web Service (Program 2)
- Automated audio clipping and merging
- Email-based output delivery

The system is modular, deployable, and scalable for academic and demonstration purposes.

---
