#!/usr/bin/env python3
import os
from io import BytesIO
from flask import Flask, request, send_file, render_template_string, render_template
from PIL import Image, ImageDraw, ImageFont
from findawards import findAllAwards as findAwards

VERSION = '0.1.1'

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/select', methods=['GET'])
def selectOne():
    # 1. Fetch values from query parameters
    call = request.args.get('call', '').strip()

    if not call:
        return "Error: MOQP Station call  parameter is required.", 400

    #Get certificates for this station from .csv (.tsv) file
    station = call.upper()
    awlo = findAwards(f='allcerts.tsv',
                      c=station,
                      showmeFile='showme.tsv',
                      moFile='missouri.tsv')

    if not awlo.awlist:
        return f'STATION callsign {station} not found.', 400

    ap = []
    for a in awlo.awlist:
        #print(f'{a=}')
        station = a["STATION"].upper()
        name = a["NAME"].upper()
        place = a["RANK"].upper()
        award = a["AWARD"].upper()
        link =''
        display = ''

        if 'SPELL ' not in  award:
             #award = f"{place} {award}" 
             display = f"{place} {award}"
             link = f"./generate?station={station}&ops={a['OPERATORS']}&name={name}&place={place}&award={award}"
        else:
            # SHOWME or MISSOURI
            display = award
            if 'SHOWME' in award:
                award = f'S-{a["S"]} H-{a["H"]} O-{a["O"]} W-{a["W"]} M-{a["M"]} E-{a["E"]}'
                link = f"./genshowme?station={a['STATION']}&ops={a['OPERATORS']}&name={a['NAME']}&award={award}"
            elif 'MISSOURI' in award:
                award =f'M-{a["M"]} I-{a["I1"]} S-{a["S1"]} S-{a["S2"]} O-{a["O"]} U-{a["U"]} R-{a["R"]} I-{a["I2"]}'
                link = f"./genmissouri?station={a['STATION']}&ops={a['OPERATORS']}&name={a['NAME']}&award={award}"
            else:
                print(f"""I don't know how to {award} ***""")
        ap.append({"station": station, "name": name, "place": place, "award": award, "display": display, "link": link})
    return render_template('select.html', awl=ap)

@app.route('/generate', methods=['GET'])
def generate_certificate():

    # ==========================================
    # CONFIGURATION: FIX COORDINATES HERE
    # ==========================================
    # Target X coordinates should be the exact horizontal CENTER of your placeholder zones.
    # STATION
    STATION_CENTER_X = 1298   # Center pixel column for STATION
    STATION_BASE_Y = 1137      # Top pixel row where Name text should start

    #NAME
    NAME_CENTER_X = 1298
    NAME_BASE_Y = 1420

    OPS_CENTER_X = 1298
    OPS_BASE_Y = 1660

    PLACE_CENTER_X = 1298
    PLACE_BASE_Y = 1980

    AWARD_CENTER_X = 1298  # Center pixel column for Award
    AWARD_BASE_Y = 2080     # Top pixel row where Award text should start
    # ==========================================

    name = request.args.get('name', '').strip()
    ops = request.args.get('ops', '').strip()
    place = request.args.get('place').strip()
    award = request.args.get('award', '').strip()
    station = request.args.get('station', '').strip()

    try:
        # 2. Load the base PNG template
        template_path = os.path.join('templates', 'images/certificate_template.png')
        image = Image.open(template_path).convert("RGB")
        draw = ImageDraw.Draw(image)

        print(f'Certificate width = {image.width}')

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

        # 5 Draw Name (Calculate offset to keep it centered on NAME_CENTER_X)
        name_bbox = draw.textbbox((0, 0), name, font=name_font)
        name_width = name_bbox[2] - name_bbox[0]
        name_x = NAME_CENTER_X - (name_width / 2)
        draw.text((name_x, NAME_BASE_Y), name, font=name_font, fill=(0, 0, 0))

        # 6 Draw OPERATORS (Calculate offset to keep it centered on NAME_CENTER_X)
        ops_bbox = draw.textbbox((0, 0), ops, font=ops_font)
        ops_width = ops_bbox[2] - ops_bbox[0]
        ops_x = OPS_CENTER_X - (ops_width / 2)
        draw.text((ops_x, OPS_BASE_Y), ops, font=ops_font, fill=(0, 0, 0))

        fullaward=f'{place} {award}'
        faw_bbox = draw.textbbox((0,0), fullaward, font=award_font)
        faw_width = faw_bbox[2] - faw_bbox[0]
        print(f'full award box width = {faw_bbox[2] - faw_bbox[0]}')
        if (faw_width <= (image.width *.8)):
            award = fullaward # Add PLACE text to the front end of award
        else: # Draw separate PLACE and AWARD lines 

            # 7.1 Draw Place (Calculate offset to keep it centered on PLACE_CENTER_X)
            place_bbox = draw.textbbox((0, 0), place, font=award_font)
            place_width = place_bbox[2] - place_bbox[0]
            place_x = AWARD_CENTER_X - (place_width / 2)
            draw.text((place_x, PLACE_BASE_Y), place, font=award_font, fill=(40, 40, 40))

        # 7.2 Draw Award (Calculate offset to keep it centered on AWARD_CENTER_X)
        award_bbox = draw.textbbox((0, 0), award, font=award_font)
        award_width = award_bbox[2] - award_bbox[0]
        award_x = AWARD_CENTER_X - (award_width / 2)
        draw.text((award_x, AWARD_BASE_Y), award, font=award_font, fill=(40, 40, 40))

        # 8. Stream file straight out of memory
        img_io = BytesIO()
        image.save(img_io, 'PNG')
        img_io.seek(0)

        safe_filename = f"certificate_{name.replace(' ', '_').replace(',','_')}.png"
        return send_file(
            img_io, 
            mimetype='image/png', 
            as_attachment=True, 
            download_name=safe_filename
        )

    except Exception as e:
        return f"An error occurred: {str(e)}", 500

@app.route('/genshowme', methods=['GET'])
def generate_showme():

    name = request.args.get('name', '').strip()
    ops = request.args.get('ops', '').strip()
    award = request.args.get('award', '').strip()
    station = request.args.get('station', '').strip()

    # ==========================================
    # Target X coordinates should be the exact horizontal CENTER of your placeholder zones.
    # STATION
    STATION_CENTER_X = 1640   # Center pixel column for Name
    STATION_BASE_Y = 615      # Top pixel row where Name text should start

    #NAME
    NAME_CENTER_X = 1640
    NAME_BASE_Y = 730

    OPS_CENTER_X = 1640
    OPS_BASE_Y = 805

    PLACE_CENTER_X = 1298
    PLACE_BASE_Y = 1890

    AWARD_CENTER_X = 1640  # Center pixel column for Award
    AWARD_BASE_Y = 875     # Top pixel row where Award text should start
# ==========================================

    try:
        # 2. Load the base PNG template
        template_path = os.path.join('templates', 'images/showme_template.png')
        image = Image.open(template_path).convert("RGB")
        draw = ImageDraw.Draw(image)

        # 3. Load scalable system fonts
        try:
            name_font = ImageFont.truetype("arial.ttf", 60)   # Larger for Name
            award_font = ImageFont.truetype("arial.ttf", 75)  # Smaller for Award
            ops_font = ImageFont.truetype("arial.ttf", 60)  # Smaller for Award
            station_font = ImageFont.truetype("arial.ttf", 90)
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

        safe_filename = f"showme_{name.replace(' ', '_').replace(',','_')}.png"
        return send_file(
            img_io, 
            mimetype='image/png', 
            as_attachment=True, 
            download_name=safe_filename
        )

    except Exception as e:
        return f"An error occurred: {str(e)}", 500


@app.route('/genmissouri', methods=['GET'])
def generate_missouri():

    name = request.args.get('name', '').strip()
    ops = request.args.get('ops', '').strip()
    award = request.args.get('award', '').strip()
    station = request.args.get('station', '').strip()
    # ==========================================
    # Target X coordinates should be the exact horizontal CENTER of your placeholder zones.
    # STATION
    STATION_CENTER_X = 1235   # Center pixel column for Name
    STATION_BASE_Y = 600      # Top pixel row where Name text should start

    #NAME
    NAME_CENTER_X = 1235
    NAME_BASE_Y = 710

    OPS_CENTER_X = 1235
    OPS_BASE_Y = 825

    #PLACE_CENTER_X = 1298
    #PLACE_BASE_Y = 1890

    AWARD_CENTER_X = 1235  # Center pixel column for Award
    AWARD_BASE_Y = 2515     # Top pixel row where Award text should start
# ==========================================
    try:
        # 2. Load the base PNG template
        template_path = os.path.join('templates', 'images/missouri_template.png')
        image = Image.open(template_path).convert("RGB")
        draw = ImageDraw.Draw(image)

        # 3. Load scalable system fonts
        try:
            name_font = ImageFont.truetype("arial.ttf", 60)   # Larger for Name
            award_font = ImageFont.truetype("arial.ttf", 75)  # Smaller for Award
            ops_font = ImageFont.truetype("arial.ttf", 60)  # Smaller for Award
            station_font = ImageFont.truetype("arial.ttf", 90)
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

        safe_filename = f"missouri_{name.replace(' ', '_').replace(',','_')}.png"
        return send_file(
            img_io, 
            mimetype='image/png', 
            as_attachment=True, 
            download_name=safe_filename
        )

    except Exception as e:
        return f"An error occurred: {str(e)}", 500

@app.route('/test')
def test():
    fruits = ['apple', 'orange', 'pear', 'pineapple', 'durian']
    return render_template(
        'test.html',
        name='bob',
        age=40,
        fruits=a
    )


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
