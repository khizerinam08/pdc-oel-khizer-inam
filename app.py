from flask import Flask, request, jsonify, render_template
import requests

app = Flask(__name__)

# Replace 'products' with your actual collection name
SOLR_URL = "http://localhost:8983/solr/products/select"

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/search', methods=['GET'])
def search():
    query = request.args.get('q', '*:*')
    if query.strip() == '':
        query = '*:*'
    country_filter = request.args.get('Country', '')
    start = request.args.get('start', '0')
    sort_param = request.args.get('sort', '')
    
    params = {
        'q': query,
        'defType': 'edismax',
        'qf': 'Description StockCode Country',
        'wt': 'json',
        'rows': 10,
        'start': start,
        'facet': 'true',
        'facet.field': 'Country',
        'hl': 'true',
        'hl.fl': 'Description'
    }
    
    if sort_param:
        params['sort'] = sort_param
    
    if country_filter:
        params['fq'] = f'Country:"{country_filter}"'

    try:
        response = requests.get(SOLR_URL, params=params)
        response.raise_for_status()
        return jsonify(response.json())
    except requests.exceptions.RequestException as e:
        return jsonify({'error': str(e)}), 500

@app.route('/autocomplete', methods=['GET'])
def autocomplete():
    query = request.args.get('q', '')
    if not query:
        return jsonify([])
    
    # Simple autocomplete by searching the description field for the query string
    params = {
        'q': f'Description:*{query}*',
        'wt': 'json',
        'rows': 5,
        'fl': 'Description'
    }
    
    try:
        response = requests.get(SOLR_URL, params=params)
        response.raise_for_status()
        data = response.json()
        
        suggestions = []
        if 'response' in data and 'docs' in data['response']:
            for doc in data['response']['docs']:
                if 'Description' in doc:
                    desc = doc['Description']
                    if isinstance(desc, list):
                        desc = desc[0]
                    if desc not in suggestions:
                        suggestions.append(desc)
                        
        return jsonify(suggestions)
    except requests.exceptions.RequestException:
        # Fallback to empty suggestions if error occurs
        return jsonify([])

if __name__ == '__main__':
    app.run(debug=True)
