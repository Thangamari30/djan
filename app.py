from flask import Flask, render_template, request, send_file,redirect,url_for
import matplotlib.pyplot as plt
import pandas as pd
import os
from datetime import datetime

app = Flask(__name__)

# Ensure folders exist
os.makedirs("static", exist_ok=True)
os.makedirs("data", exist_ok=True)
REPORT_FILE = "data/reports.csv"


# --- Water Quality Logic ---
def analyze_water(pH, DO, turbidity, temp, TDS):
    status = []
    if 6.5 <= pH <= 8.5:
        status.append("pH: ✅ Good")
    else:
        status.append("pH: ⚠️ Out of range")

    if DO >= 5:
        status.append("Dissolved Oxygen: ✅ Good")
    else:
        status.append("Dissolved Oxygen: ⚠️ Low")

    if turbidity <= 5:
        status.append("Turbidity: ✅ Clear")
    else:
        status.append("Turbidity: ⚠️ High")

    if temp <= 30:
        status.append("Temperature: ✅ Normal")
    else:
        status.append("Temperature: ⚠️ Too High")

    if TDS <= 500:
        status.append("TDS: ✅ Acceptable")
    else:
        status.append("TDS: ⚠️ Too High")

    # Calculate score
    score = sum([
        6.5 <= pH <= 8.5,
        DO >= 5,
        turbidity <= 5,
        temp <= 30,
        TDS <= 500
    ])

    if score >= 4:
        quality = "✅ Safe for Drinking"
    elif 2 <= score < 4:
        quality = "⚠️ Moderately Polluted"
    else:
        quality = "❌ Unsafe for Use"

    return status, quality


# --- Routes ---
@app.route('/')
def home():
    return render_template('index.html', active_page='home', title='Home | AquaSense')


@app.route('/analyze', methods=['POST'])
def analyze():
    pH = float(request.form['ph'])
    DO = float(request.form['do'])
    turbidity = float(request.form['turbidity'])
    temp = float(request.form['temperature'])
    TDS = float(request.form['tds'])

    status, quality = analyze_water(pH, DO, turbidity, temp, TDS)

    # Generate chart
    parameters = ['pH', 'DO', 'Turbidity', 'Temp', 'TDS']
    values = [pH, DO, turbidity, temp, TDS]

    plt.figure(figsize=(6, 4))
    plt.bar(parameters, values, color='teal')
    plt.ylabel("Values")
    plt.title("Water Quality Parameters")
    plt.tight_layout()
    chart_path = 'static/water_chart.png'
    plt.savefig(chart_path)
    plt.close()

    # --- Save to CSV ---
    new_entry = {
        "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "pH": pH,
        "DO": DO,
        "Turbidity": turbidity,
        "Temperature": temp,
        "TDS": TDS,
        "Quality": quality
    }

    if os.path.exists(REPORT_FILE):
        df = pd.read_csv(REPORT_FILE)
        df = pd.concat([df, pd.DataFrame([new_entry])], ignore_index=True)
    else:
        df = pd.DataFrame([new_entry])

    df.to_csv(REPORT_FILE, index=False)

    return render_template(
        'result.html',
        status=status,
        quality=quality,
        chart='/' + chart_path,
        title='Results | AquaSense'
    )


@app.route('/reports')
def reports():
    if os.path.exists(REPORT_FILE):
        df = pd.read_csv(REPORT_FILE)
        records = df.to_dict(orient='records')
    else:
        records = []
    return render_template('reports.html', active_page='reports', title='Reports | AquaSense', records=records)


@app.route('/download')
def download_report():
    if os.path.exists(REPORT_FILE):
        return send_file(REPORT_FILE, as_attachment=True)
    else:
        return "No reports found."


@app.route('/about')
def about():
    return render_template('about.html', active_page='about', title='About | AquaSense')

@app.route('/delete_report/<int:index>', methods=['POST'])
def delete_report(index):
    if os.path.exists(REPORT_FILE):
        df = pd.read_csv(REPORT_FILE)
        if 0 <= index < len(df):
            df = df.drop(index).reset_index(drop=True)
            df.to_csv(REPORT_FILE, index=False)
    return redirect(url_for('reports'))



if __name__ == '__main__':
    app.run(debug=True)
