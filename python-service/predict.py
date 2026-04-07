from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
import re
import nltk
import os
import logging

app = Flask(__name__)
CORS(app)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

nltk_data_dir = '/opt/render/project/src/python-service/nltk_data'
os.makedirs(nltk_data_dir, exist_ok=True)
nltk.data.path.append(nltk_data_dir)

try:
  if not os.path.exists(os.path.join(nltk_data_dir, 'tokenizers/punkt')):
    nltk.download('punkt', download_dir=nltk_data_dir)
  if not os.path.exists(os.path.join(nltk_data_dir, 'tokenizers/punkt_tab')):
    nltk.download('punkt_tab', download_dir=nltk_data_dir)
  if not os.path.exists(os.path.join(nltk_data_dir, 'corpora/stopwords')):
    nltk.download('stopwords', download_dir=nltk_data_dir)
except Exception as e:
  logger.error(f"Error downloading NLTK data: {e}")

stop_words = set(stopwords.words('english')) - {"not", "without"}

with open('model.pkl', 'rb') as f:
  model = pickle.load(f)
with open('tfidf.pkl', 'rb') as f:
  tfidf = pickle.load(f)

def clean_text(text):
  if not isinstance(text, str) or not text:
    return ""
  text = text.lower()
  text = re.sub(r'[^a-zA-Z0-9\s.,:\'"]', '', text)  # Keep quotes, colons
  tokens = word_tokenize(text)
  tokens = [word for word in tokens if word not in stop_words]
  return ' '.join(tokens)

@app.route('/predict', methods=['POST'])
def predict():
  text = request.json.get('text')
  if not text:
    return jsonify({'error': 'Text is required'}), 400
  try:
    cleaned_text = clean_text(text)
    text_tfidf = tfidf.transform([cleaned_text])
    prediction = model.predict(text_tfidf)[0]
    logger.info(f"Input: {text}, Cleaned: {cleaned_text}, Prediction: {prediction}")
    return jsonify({'prediction': int(prediction)})
  except Exception as e:
    logger.error(f"Error processing request: {e}")
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
  app.run(host='0.0.0.0', port=5001)