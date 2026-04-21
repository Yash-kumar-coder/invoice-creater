from flask import Flask, request, send_file, jsonify, send_from_directory
from flask_cors import CORS
import os
from io import BytesIO
from weasyprint import HTML

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, '..', 'frontend')

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')
CORS(app)

@app.route('/')
def index():
    return send_from_directory(FRONTEND_DIR, 'index.html')


@app.route('/api/generate-pdf', methods=['POST'])
def generate_pdf():
    try:
        # 🔹 frontend HTML read karo
        html_path = os.path.join(FRONTEND_DIR, 'index.html')

        with open(html_path, 'r', encoding='utf-8') as f:
            html_content = f.read()

        # 🔹 Convert HTML → PDF
        pdf_io = BytesIO()
        HTML(string=html_content, base_url=FRONTEND_DIR).write_pdf(pdf_io)
        pdf_io.seek(0)

        return send_file(
            pdf_io,
            mimetype='application/pdf',
            as_attachment=True,
            download_name="GCN.pdf"
        )

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/health')
def health():
    return jsonify({'status': 'ok'})


if __name__ == '__main__':
    app.run(debug=True, port=5000)