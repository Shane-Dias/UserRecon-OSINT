from flask import Flask, render_template, request, jsonify, send_file
from utils.social_media_checker import SocialMediaChecker
from utils.breach_checker import BreachChecker
from utils.domain_checker import DomainChecker
import json
import os
from datetime import datetime
import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import csv

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scan', methods=['POST'])
def scan_identity():
    data = request.json
    identifier = data.get('identifier', '')
    scan_type = data.get('type', 'username')  # username or email
    
    if not identifier:
        return jsonify({'error': 'Identifier is required'}), 400
    
    # Initialize checkers
    social_checker = SocialMediaChecker()
    breach_checker = BreachChecker()
    
    results = {
        'identifier': identifier,
        'type': scan_type,
        'timestamp': datetime.now().isoformat(),
        'social_media': {},
        'breaches': [],
        'summary': {
            'platforms_checked': 0,
            'platforms_found': 0,
            'breaches_found': 0
        }
    }
    
    try:
        # Social media scan
        if scan_type == 'username':
            social_results = social_checker.check_username(identifier)
            # For username, check username breaches
            breach_results = breach_checker.check_username_breaches(identifier)
        else:
            social_results = social_checker.check_email(identifier)
            # For email, check email breaches
            breach_results = breach_checker.check_email(identifier)
        
        results['social_media'] = social_results
        results['breaches'] = breach_results
        
        # Calculate summary
        results['summary']['platforms_checked'] = len(social_results)
        results['summary']['platforms_found'] = sum(1 for platform in social_results.values() if platform.get('found', False))
        results['summary']['breaches_found'] = len(breach_results) if breach_results else 0
        
        return jsonify(results)
        
    except Exception as e:
        return jsonify({
            'error': f'Scan failed: {str(e)}',
            'identifier': identifier,
            'type': scan_type,
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/export/pdf', methods=['POST'])
def export_pdf():
    data = request.json
    identifier = data.get('identifier', '')
    results = data.get('results', {})
    
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Title
    p.setFont("Helvetica-Bold", 16)
    p.drawString(50, height - 50, f"UserRecon Investigation Report")
    p.setFont("Helvetica", 12)
    p.drawString(50, height - 70, f"Target: {identifier}")
    p.drawString(50, height - 90, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    y_position = height - 120
    
    # Summary
    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y_position, "Summary")
    y_position -= 20
    p.setFont("Helvetica", 10)
    
    summary = results.get('summary', {})
    p.drawString(50, y_position, f"Platforms Checked: {summary.get('platforms_checked', 0)}")
    y_position -= 15
    p.drawString(50, y_position, f"Platforms Found: {summary.get('platforms_found', 0)}")
    y_position -= 15
    p.drawString(50, y_position, f"Breaches Found: {summary.get('breaches_found', 0)}")
    y_position -= 30
    
    # Social Media Results
    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y_position, "Social Media Presence")
    y_position -= 20
    p.setFont("Helvetica", 10)
    
    social_media = results.get('social_media', {})
    for platform, data in social_media.items():
        if y_position < 100:
            p.showPage()
            y_position = height - 50
            p.setFont("Helvetica", 10)
        
        status = "✓ FOUND" if data.get('found') else "✗ NOT FOUND"
        p.drawString(50, y_position, f"{platform}: {status}")
        y_position -= 15
        
        if data.get('found'):
            if data.get('url'):
                p.drawString(70, y_position, f"URL: {data.get('url')}")
                y_position -= 15
            if data.get('bio'):
                bio = data.get('bio', '')[:100] + "..." if len(data.get('bio', '')) > 100 else data.get('bio', '')
                p.drawString(70, y_position, f"Bio: {bio}")
                y_position -= 15
        y_position -= 5
    
    # Breach Results
    breaches = results.get('breaches', [])
    if breaches:
        y_position -= 10
        p.setFont("Helvetica-Bold", 14)
        p.drawString(50, y_position, "Data Breaches")
        y_position -= 20
        p.setFont("Helvetica", 10)
        
        for breach in breaches:
            if y_position < 100:
                p.showPage()
                y_position = height - 50
                p.setFont("Helvetica", 10)
            
            p.drawString(50, y_position, f"• {breach}")
            y_position -= 15
    
    p.save()
    buffer.seek(0)
    
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"UserRecon_Report_{identifier}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
        mimetype='application/pdf'
    )

@app.route('/export/csv', methods=['POST'])
def export_csv():
    data = request.json
    identifier = data.get('identifier', '')
    results = data.get('results', {})
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow(['UserRecon Investigation Report'])
    writer.writerow(['Target:', identifier])
    writer.writerow(['Generated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
    writer.writerow([])
    
    # Summary
    writer.writerow(['SUMMARY'])
    summary = results.get('summary', {})
    writer.writerow(['Platforms Checked', summary.get('platforms_checked', 0)])
    writer.writerow(['Platforms Found', summary.get('platforms_found', 0)])
    writer.writerow(['Breaches Found', summary.get('breaches_found', 0)])
    writer.writerow([])
    
    # Social Media
    writer.writerow(['SOCIAL MEDIA PRESENCE'])
    writer.writerow(['Platform', 'Status', 'URL', 'Bio'])
    
    social_media = results.get('social_media', {})
    for platform, data in social_media.items():
        status = 'FOUND' if data.get('found') else 'NOT FOUND'
        url = data.get('url', '')
        bio = data.get('bio', '')[:100] + "..." if len(data.get('bio', '')) > 100 else data.get('bio', '')
        writer.writerow([platform, status, url, bio])
    
    # Breaches
    breaches = results.get('breaches', [])
    if breaches:
        writer.writerow([])
        writer.writerow(['DATA BREACHES'])
        for breach in breaches:
            writer.writerow([breach])
    
    output.seek(0)
    
    return send_file(
        io.BytesIO(output.getvalue().encode()),
        as_attachment=True,
        download_name=f"UserRecon_Report_{identifier}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mimetype='text/csv'
    )
@app.route('/scan/domain', methods=['POST'])
def scan_domain():
    data = request.json
    email = data.get('email', '')
    
    if '@' not in email:
        return jsonify({'error': 'Invalid email address'})
    
    domain_checker = DomainChecker()
    results = domain_checker.check_domain_from_email(email)
    
    return jsonify(results)

if __name__ == '__main__':
    app.run(debug=True)