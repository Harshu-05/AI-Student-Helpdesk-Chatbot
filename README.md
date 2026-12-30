\# AI Student Helpdesk Chatbot



\## Project Overview



AI Student Helpdesk Chatbot is a machine-learning-based web application developed using Python and Flask. It helps students get answers to common college-related questions through an interactive chatbot interface.



The chatbot uses Natural Language Processing (NLP), TF-IDF vectorization and a Linear Support Vector Classifier (LinearSVC) to identify the intent behind a student's question and provide an appropriate predefined response.



\## Features



\- Interactive web-based chatbot.

\- Machine-learning-based intent classification.

\- Supports 13 student-related intents.

\- TF-IDF text vectorization.

\- LinearSVC classification algorithm.

\- Keyword-based response selection for college facilities.

\- Out-of-scope question detection.

\- Empty and invalid input validation.

\- Predefined responses for student queries.



\## Supported Intents



1\. Admission

2\. Contact

3\. Courses

4\. Facilities

5\. Fees

6\. Goodbye

7\. Greeting

8\. Internship

9\. Office Hours

10\. Placement

11\. Scholarship

12\. Thanks

13\. Unknown Help



\## Technologies Used



\- Python 3.14

\- Flask

\- Scikit-learn

\- TF-IDF Vectorizer

\- LinearSVC

\- Joblib

\- HTML

\- CSS

\- JavaScript

\- JSON



\## Project Structure



```text

AI\_Student\_Chatbot/

│

├── app.py

├── train\_model.py

├── merge\_datasets.py

├── intents.json

├── intents\_backup.json

├── intents\_merged\_preview.json

├── requirements.txt

├── README.md

├── .env.example

│

├── datasets/

│   └── kaggle\_intents.json

│

├── models/

│   └── intent\_model.joblib

│

├── static/

│   ├── app.js

│   ├── chat.js

│   └── style.css

│

├── templates/

│   ├── admin.html

│   ├── admin\_bootstrap.html

│   ├── admin\_login.html

│   ├── base.html

│   ├── index.html

│   ├── login.html

│   ├── placement.html

│   ├── placement\_result.html

│   ├── register.html

│   ├── scholarship.html

│   └── student.html

│

└── venv/

```



\*\*Note:\*\* The current chatbot application uses an HTML interface embedded in `app.py`. The separate static assets and templates are included in the repository but are not currently referenced by the three active Flask routes.



\## Installation and Execution



\### 1. Navigate to the project directory



```cmd

cd /d D:\\AI\_Student\_Chatbot

```



\### 2. Create a virtual environment



```cmd

python -m venv venv

```



\### 3. Activate the virtual environment



```cmd

venv\\Scripts\\activate

```



\### 4. Install dependencies



```cmd

python -m pip install -r requirements.txt

```



\### 5. Train the machine-learning model



```cmd

python train\_model.py

```



\### 6. Run the Flask application



```cmd

python app.py

```



\### 7. Open the chatbot



Open the following address in your browser:



http://127.0.0.1:5000



\## Application Routes



| Route | Method | Description |

|---|---|---|

| `/` | GET | Displays the chatbot interface |

| `/chat` | POST | Processes student questions and returns responses |

| `/health` | GET | Checks application status |



\## Model Development



The chatbot follows these steps:



1\. Collect student questions from the intent dataset.

2\. Convert text into numerical features using TF-IDF.

3\. Train a LinearSVC classification model.

4\. Predict the intent of incoming student questions.

5\. Select an appropriate predefined response.

6\. Apply keyword-based response selection for facilities-related questions.

7\. Use a decision-score threshold to identify out-of-scope questions.



The trained model is saved using Joblib in the `models` directory and loaded by the Flask application.



\## Model Evaluation



The latest recorded model evaluation produced:



\- Cross-validation accuracy: \*\*82.57%\*\*

\- Holdout accuracy: \*\*84.80%\*\*



These results are based on the available dataset and one holdout split. Actual performance may vary with new, unseen student questions.



\## Limitations



\- The chatbot currently supports English-language queries.

\- Responses are based on predefined dataset information.

\- It does not generate responses using a large language model.

\- College-specific information should be verified with the official college administration.

\- The out-of-scope decision-score threshold is experimental and may require further calibration.



\## Future Enhancements



\- Add multilingual support.

\- Integrate a generative AI model.

\- Introduce voice-based interaction.

\- Expand the training dataset.

\- Improve intent classification and out-of-scope detection.

\- Connect the chatbot to a college information database.



\## Author



Developed as an academic minor project in Computer Science and Engineering.

