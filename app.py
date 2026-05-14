#!/usr/bin/env python
import os
from io import BytesIO
from flask import Flask, request, send_file, render_template_string
from PIL import Image, ImageDraw, ImageFont
from findawards import findAwards

app = Flask(__name__)

LANDING_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Certificate Generator</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
    <h2>Download Your MOQP Certificate(s)</h2>
    <form action="/select" method="get">
        <input type="text" name="call" placeholder="Enter MOQP Callsign" required><br><br>
        <button type="submit">Get Certificate</button>
    </form>
</body>
</html>
"""

# ==========================================
# CONFIGURATION: FIX COORDINATES HERE
# ==========================================
# Target X coordinates should be the exact horizontal CENTER of your placeholder zones.
# STATION
STATION_CENTER_X = 1298   # Center pixel column for Name
STATION_BASE_Y = 1137      # Top pixel row where Name text should start

#NAME
NAME_CENTER_X = 1298
NAME_BASE_Y = 1420

OPS_CENTER_X = 1298
OPS_BASE_Y = 1660

PLACE_CENTER_X = 1298
PLACE_BASE_Y = 1890

AWARD_CENTER_X = 1298  # Center pixel column for Award
AWARD_BASE_Y = 2080     # Top pixel row where Award text should start
# ==========================================

@app.route('/')
def home():
    return render_template_string(LANDING_PAGE)

@app.route('/select', methods=['GET'])
def selectOne():
    # 1. Fetch values from query parameters
    call = request.args.get('call', '').strip()

    if not call:
        return "Error: MOQP Station call  parameter is required.", 400

    #Get certificates for this station from .csv (.tsv) file
    station = call.upper()
    awlo = findAwards('allcerts.tsv', station)

    if not awlo.awlist:
        return f'STATION callsign {station} not found.', 400

    awl=awlo.awlist

    # Select your certificate from a list
    tempstg = """<!DOCTYPE html>
<html>
<head>
    <title>Select Your Certificate</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
    <h2>Select Your Certificate:</h2>
    <table>
    <tr><th>ID</th><th>STATION</th><th>NAME</th><th>AWARD</th><th>DOWNLOAD</th></tr>"""
    i=1
    for a in awl:
        #print(f'{a=}')
        award = f'{a["RANK"]} {a["AWARD"].upper()}'
        #name = f'{a["NAME"]}'
        #ops = f'{a["OPERATORS"]}'
        #station = f'{a["STATION"]}'
        #print(f'{award=}, {name=}, {ops=}, {station=}')
        tempstg += f"""<tr><td>{i}</td><td>{a['STATION']}</td><td>{a['NAME']}</td><td>{award}</td>
                       <td><a href='./generate?station={a['STATION']}&ops={a['OPERATORS']}&name={a['NAME']}&award={award}'>Download</a></td></tr>"""
        i+=1
    tempstg += """
    </table>
</body>
</html>
    """
    return render_template_string(tempstg)

@app.route('/generate', methods=['GET'])
def generate_certificate():

    name = request.args.get('name', '').strip()
    ops = request.args.get('ops', '').strip()
    award = request.args.get('award', '').strip()
    station = request.args.get('station', '').strip()


    #award = f'{awl[0]["RANK"]} {awl[0]["AWARD"]}'
    #name = f'{awl[0]["NAME"]}'
    #ops = f'{awl[0]["OPERATORS"]}'
    #station = f'{awl[0]["STATION"]}'

    try:
        # 2. Load the base PNG template
        template_path = os.path.join('templates', 'certificate_template.png')
        image = Image.open(template_path).convert("RGB")
        draw = ImageDraw.Draw(image)

        # 3. Load scalable system fonts
        try:
            name_font = ImageFont.truetype("arial.ttf", 120)   # Larger for Name
            award_font = ImageFont.truetype("arial.ttf", 90)  # Smaller for Award
            ops_font = ImageFont.truetype("arial.ttf", 60)  # Smaller for Award
            station_font = ImageFont.truetype("arial.ttf", 100)
        except IOError:
            name_font = ImageFont.load_default()
            award_font = ImageFont.load_default()

        # 4.0 Draw STATION callsign  (Calculate offset to keep it centered on NAME_CENTER_X)
        station_bbox = draw.textbbox((0, 0), station, font=station_font)
        station_width = station_bbox[2] - station_bbox[0]
        station_x = STATION_CENTER_X - (station_width / 2)
        draw.text((station_x, STATION_BASE_Y), station, font=station_font, fill=(0, 0, 0))

        # 4.1 Draw Name (Calculate offset to keep it centered on NAME_CENTER_X)
        name_bbox = draw.textbbox((0, 0), name, font=name_font)
        name_width = name_bbox[2] - name_bbox[0]
        name_x = NAME_CENTER_X - (name_width / 2)
        draw.text((name_x, NAME_BASE_Y), name, font=name_font, fill=(0, 0, 0))

        # 4.2 Draw OPERATORS (Calculate offset to keep it centered on NAME_CENTER_X)
        ops_bbox = draw.textbbox((0, 0), ops, font=ops_font)
        ops_width = ops_bbox[2] - ops_bbox[0]
        ops_x = OPS_CENTER_X - (ops_width / 2)
        draw.text((ops_x, OPS_BASE_Y), ops, font=ops_font, fill=(0, 0, 0))

        # 5. Draw Award (Calculate offset to keep it centered on AWARD_CENTER_X)
        award_bbox = draw.textbbox((0, 0), award, font=award_font)
        award_width = award_bbox[2] - award_bbox[0]
        award_x = AWARD_CENTER_X - (award_width / 2)
        draw.text((award_x, AWARD_BASE_Y), award, font=award_font, fill=(40, 40, 40))

        # 6. Stream file straight out of memory
        img_io = BytesIO()
        image.save(img_io, 'PNG')
        img_io.seek(0)

        safe_filename = f"certificate_{name.replace(' ', '_')}.png"
        return send_file(
            img_io, 
            mimetype='image/png', 
            as_attachment=True, 
            download_name=safe_filename
        )

    except Exception as e:
        return f"An error occurred: {str(e)}", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
