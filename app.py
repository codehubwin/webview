from flask import Flask, render_template, request, jsonify, send_file
from PIL import Image
import os
from werkzeug.utils import secure_filename
import docx2pdf
from pathlib import Path
from datetime import datetime
import zipfile
import io
import mimetypes
from pillow_heif import register_heif_opener, HeifImagePlugin

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['ALLOWED_EXTENSIONS'] = {'jpg', 'jpeg', 'png', 'heic', 'webp', 'doc', 'docx', 'jfif', 'gif', 'heif'}

# Register HEIF opener with PIL
register_heif_opener()

# Create uploads directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Define MIME types for different formats
MIME_TYPES = {
    'jpg': ['image/jpeg', 'image/jpg'],
    'jpeg': ['image/jpeg', 'image/jpg'],
    'png': ['image/png'],
    'heic': ['image/heic', 'image/heif', 'image/heic-sequence'],
    'webp': ['image/webp'],
    'gif': ['image/gif']
}

def allowed_file(filename, allowed_formats=None):
    if allowed_formats is None:
        allowed_formats = app.config['ALLOWED_EXTENSIONS']
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_formats

def validate_mime_type(file, expected_format):
    # Special handling for HEIC files as their MIME type might not be properly detected
    if expected_format.lower() == 'heic' and file.filename.lower().endswith(('.heic', '.heif')):
        return True
    
    # Special handling for PNG files
    if expected_format.lower() == 'png' and file.filename.lower().endswith('.png'):
        return True
        
    # Get MIME type from the file
    mime_type = mimetypes.guess_type(file.filename)[0]
    if not mime_type:
        # Fallback to file extension check
        if expected_format.lower() == 'heic' and file.filename.lower().endswith(('.heic', '.heif')):
            return True
        if expected_format.lower() == 'png' and file.filename.lower().endswith('.png'):
            return True
        return False
    
    # Get allowed MIME types for the format
    allowed_mimes = MIME_TYPES.get(expected_format.lower(), [])
    return mime_type.lower() in allowed_mimes

def convert_heic_to_pil(input_path):
    """Convert HEIC file to PIL Image"""
    try:
        # Try using pillow_heif first
        heif_file = HeifImagePlugin.open_heif(input_path)
        image = Image.frombytes(
            heif_file.mode,
            heif_file.size,
            heif_file.data,
            "raw",
            heif_file.mode,
            heif_file.stride,
        )
        return image
    except Exception as e:
        print(f"Error converting HEIC using pillow_heif: {str(e)}")
        # Fallback to regular PIL open
        try:
            return Image.open(input_path)
        except Exception as e:
            raise Exception(f"Failed to convert HEIC file: {str(e)}")

@app.route('/')
def index():
    return render_template('index.html', now=datetime.now())

@app.route('/about')
def about():
    return render_template('about.html', now=datetime.now())

@app.route('/contact')
def contact():
    return render_template('contact.html', now=datetime.now())

@app.route('/privacy')
def privacy():
    return render_template('privacy.html', now=datetime.now())

@app.route('/terms')
def terms():
    return render_template('terms.html', now=datetime.now())

# Image conversion routes
@app.route('/convert/<string:from_format>-to-<string:to_format>')
def convert_page(from_format, to_format):
    return render_template('convert.html', from_format=from_format, to_format=to_format, now=datetime.now())

@app.route('/compress-<string:format>')
def compress_page(format):
    return render_template('compress.html', format=format, now=datetime.now())

@app.route('/convert/png-to-jpg')
def png_to_jpg_page():
    return render_template('convert_png_to_jpg.html', now=datetime.now())

@app.route('/api/convert/png-to-jpg', methods=['POST'])
def png_to_jpg_convert():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400

        file = request.files['file']
        if not file or file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        # Validate PNG file
        if not file.filename.lower().endswith('.png'):
            return jsonify({'error': 'File must be a PNG'}), 400

        # Save the file
        filename = secure_filename(file.filename)
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(input_path)

        # Verify file is actually a PNG
        try:
            with Image.open(input_path) as img:
                if img.format != 'PNG':
                    # Check if it's a valid image that can be converted
                    try:
                        img.verify()
                        return jsonify({'error': 'File is not a PNG but is a valid image'}), 400
                    except:
                        return jsonify({'error': 'Invalid image file'}), 400
        except Exception as e:
            return jsonify({'error': 'Invalid image file'}), 400

        # Convert to JPG
        output_filename = f"{Path(filename).stem}.jpg"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)

        try:
            with Image.open(input_path) as img:
                img = img.convert('RGB')
                img.save(output_path, format='JPEG')

            return send_file(output_path, mimetype='image/jpeg', as_attachment=True, download_name=output_filename)
        except Exception as e:
            return jsonify({'error': f'Error converting image: {str(e)}'}), 500
        finally:
            # Clean up
            try:
                if os.path.exists(input_path):
                    os.remove(input_path)
                if os.path.exists(output_path):
                    os.remove(output_path)
            except:
                pass

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/convert', methods=['POST'])
def convert():
    print("DEBUG: /api/convert endpoint called")
    print(f"DEBUG: Request form data: {request.form}")
    print(f"DEBUG: Request files: {request.files}")
    
    if 'files[]' not in request.files:
        print("DEBUG: Error - No files[] in request.files")
        return jsonify({'error': 'No files provided'}), 400
    
    files = request.files.getlist('files[]')
    if not files or files[0].filename == '':
        print("DEBUG: Error - No selected files or empty filename")
        return jsonify({'error': 'No selected files'}), 400

    from_format = request.form.get('from_format', '').lower()
    to_format = request.form.get('to_format', '').lower()
    
    print(f"DEBUG: Converting from {from_format} to {to_format}")
    print(f"DEBUG: Files: {[f.filename for f in files]}")
    print(f"DEBUG: Files content_type: {[f.content_type for f in files]}")

    if not from_format or not to_format:
        print("DEBUG: Error - Invalid conversion formats")
        return jsonify({'error': 'Invalid conversion formats'}), 400

    # Validate file types
    for file in files:
        print(f"DEBUG: Validating file: {file.filename}")
        print(f"DEBUG: Content type: {file.content_type}")
        print(f"DEBUG: MIME type: {mimetypes.guess_type(file.filename)[0]}")
        
        allowed = allowed_file(file.filename, {from_format, 'jpeg' if from_format == 'jpg' else from_format})
        valid_mime = validate_mime_type(file, from_format)
        
        print(f"DEBUG: allowed_file result: {allowed}")
        print(f"DEBUG: validate_mime_type result: {valid_mime}")
        
        if not allowed:
            print(f"DEBUG: Error - Invalid file format: {file.filename}")
            return jsonify({'error': f'Invalid file format. Only {from_format.upper()} files are allowed'}), 400
        if not valid_mime:
            print(f"DEBUG: Error - Invalid MIME type: {file.content_type}")
            return jsonify({'error': f'Invalid file type. Only {from_format.upper()} files are allowed'}), 400

    # If only one file, return it directly
    if len(files) == 1:
        try:
            file = files[0]
            filename = secure_filename(file.filename)
            input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            print(f"DEBUG: Saving file to {input_path}")
            file.save(input_path)
            
            # Verify file exists and has content
            if not os.path.exists(input_path):
                print(f"DEBUG: Error - File not saved: {input_path}")
                return jsonify({'error': 'Failed to save uploaded file'}), 400
            if os.path.getsize(input_path) == 0:
                print(f"DEBUG: Error - Empty file: {input_path}")
                return jsonify({'error': 'Uploaded file is empty'}), 400
            
            # Convert image
            output_filename = f"{Path(filename).stem}.{to_format}"
            output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
            
            try:
                if from_format == 'heic':
                    # Special handling for HEIC files
                    image = convert_heic_to_pil(input_path)
                    if to_format.lower() in ['jpg', 'jpeg']:
                        image = image.convert('RGB')
                    image.save(output_path, format=to_format.upper())
                else:
                    with Image.open(input_path) as img:
                        print(f"DEBUG: Opened image with format: {img.format}")
                        if to_format.lower() in ['jpg', 'jpeg']:
                            print("DEBUG: Converting to RGB for JPG output")
                            img = img.convert('RGB')
                        print(f"DEBUG: Saving image as {to_format.upper()} to {output_path}")
                        img.save(output_path, format=to_format.upper())
                
                response = send_file(output_path, as_attachment=True)
            except Exception as e:
                print(f"DEBUG: Conversion error: {str(e)}")
                return jsonify({'error': f'Error converting image: {str(e)}'}), 400
            finally:
                # Clean up
                try:
                    if os.path.exists(input_path):
                        os.remove(input_path)
                    if os.path.exists(output_path):
                        os.remove(output_path)
                except Exception as e:
                    print(f"DEBUG: Cleanup error: {str(e)}")
                    
            return response
            
        except Exception as e:
            print(f"DEBUG: General error: {str(e)}")
            return jsonify({'error': str(e)}), 400

    # Multiple files - create ZIP
    memory_file = io.BytesIO()
    with zipfile.ZipFile(memory_file, 'w') as zf:
        for file in files:
            try:
                filename = secure_filename(file.filename)
                input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(input_path)
                
                # Convert image
                output_filename = f"{Path(filename).stem}.{to_format}"
                output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
                
                try:
                    if from_format == 'heic':
                        # Special handling for HEIC files
                        image = convert_heic_to_pil(input_path)
                        if to_format.lower() in ['jpg', 'jpeg']:
                            image = image.convert('RGB')
                        image.save(output_path, format=to_format.upper())
                    else:
                        with Image.open(input_path) as img:
                            if to_format.lower() in ['jpg', 'jpeg']:
                                img = img.convert('RGB')
                            img.save(output_path, format=to_format.upper())
                    
                    # Add to ZIP
                    zf.write(output_path, output_filename)
                finally:
                    # Clean up individual files
                    try:
                        if os.path.exists(input_path):
                            os.remove(input_path)
                        if os.path.exists(output_path):
                            os.remove(output_path)
                    except:
                        pass
                    
            except Exception as e:
                print(f"Error converting {file.filename}: {str(e)}")
                continue

    memory_file.seek(0)
    return send_file(
        memory_file,
        mimetype='application/zip',
        as_attachment=True,
        download_name='converted_images.zip'
    )

@app.route('/api/compress', methods=['POST'])
def compress():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed'}), 400

    try:
        filename = secure_filename(file.filename)
        quality = int(request.form.get('quality', 85))
        
        # Save uploaded file
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(input_path)
        
        # Compress image
        output_filename = f"compressed_{filename}"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
        
        with Image.open(input_path) as img:
            # Convert to RGB for JPG/JPEG
            if filename.lower().endswith(('.jpg', '.jpeg')):
                img = img.convert('RGB')
            
            # Handle GIF compression
            if filename.lower().endswith('.gif') and img.is_animated:
                # Save all frames with reduced quality
                frames = []
                for frame in range(img.n_frames):
                    img.seek(frame)
                    frames.append(img.copy())
                frames[0].save(
                    output_path,
                    save_all=True,
                    append_images=frames[1:],
                    optimize=True,
                    quality=quality
                )
            else:
                # Handle static images
                img.save(output_path, quality=quality, optimize=True)
        
        # Return the compressed file
        return send_file(output_path, as_attachment=True)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    finally:
        # Clean up temporary files
        try:
            if os.path.exists(input_path):
                os.remove(input_path)
            if os.path.exists(output_path):
                os.remove(output_path)
        except:
            pass

@app.route('/debug-png-to-jpg')
def debug_png_to_jpg():
    """Special debugging route specifically for PNG to JPG conversion"""
    return render_template('debug-png-to-jpg.html')

@app.route('/api/debug-convert', methods=['POST'])
def debug_convert():
    """Debug version of convert endpoint with simplified validation"""
    try:
        print("DEBUG CONVERT: Endpoint called")
        
        if 'file' not in request.files:
            print("DEBUG CONVERT: No file in request")
            return jsonify({'error': 'No file provided'}), 400
            
        file = request.files['file']
        if not file or file.filename == '':
            print("DEBUG CONVERT: Empty filename")
            return jsonify({'error': 'No file selected'}), 400
            
        print(f"DEBUG CONVERT: Uploaded file: {file.filename}, content_type: {file.content_type}")
        
        # Verify PNG file
        if not file.filename.lower().endswith('.png'):
            print(f"DEBUG CONVERT: File {file.filename} is not a PNG")
            return jsonify({'error': 'File must be a PNG'}), 400
            
        # Save the file
        filename = secure_filename(file.filename)
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(input_path)
        print(f"DEBUG CONVERT: File saved to {input_path}")
        
        # Verify file exists and has content
        if not os.path.exists(input_path):
            print(f"DEBUG CONVERT: Error - File not saved: {input_path}")
            return jsonify({'error': 'Failed to save uploaded file'}), 400
        if os.path.getsize(input_path) == 0:
            print(f"DEBUG CONVERT: Error - Empty file: {input_path}")
            return jsonify({'error': 'Uploaded file is empty'}), 400
        
        # Verify file is actually a PNG
        try:
            with Image.open(input_path) as img:
                if img.format != 'PNG':
                    print(f"DEBUG CONVERT: File {input_path} is not a valid PNG (detected format: {img.format})")
                    return jsonify({'error': 'File is not a valid PNG'}), 400
        except Exception as e:
            print(f"DEBUG CONVERT: Error verifying PNG: {str(e)}")
            return jsonify({'error': 'Invalid PNG file'}), 400
        
        # Convert image - always to JPG
        output_filename = f"{Path(filename).stem}.jpg"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
        
        try:
            print(f"DEBUG CONVERT: Converting {input_path} to {output_path}")
            with Image.open(input_path) as img:
                img = img.convert('RGB')  # Always convert to RGB for JPG
                img.save(output_path, format='JPEG')
                print(f"DEBUG CONVERT: Conversion successful")
            
            response = send_file(output_path, as_attachment=True)
            print(f"DEBUG CONVERT: Response prepared")
            
        except Exception as e:
            print(f"DEBUG CONVERT: Conversion error: {str(e)}")
            return jsonify({'error': f'Error converting image: {str(e)}'}), 500
        finally:
            # Clean up
            try:
                if os.path.exists(input_path):
                    os.remove(input_path)
                if os.path.exists(output_path):
                    os.remove(output_path)
            except Exception as e:
                print(f"DEBUG CONVERT: Cleanup error: {str(e)}")
                
        return response
        
    except Exception as e:
        print(f"DEBUG CONVERT: General error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/direct-png-to-jpg')
def direct_png_to_jpg():
    """A direct, simplified page for PNG to JPG conversion"""
    return render_template('direct-png-to-jpg.html')

@app.route('/direct-convert', methods=['POST'])
def direct_convert():
    """Direct conversion handler with minimal complexity"""
    try:
        # Check if a file was uploaded
        if 'file' not in request.files:
            return "No file part", 400
            
        file = request.files['file']
        if file.filename == '':
            return "No selected file", 400
            
        # Check if it's a PNG file by extension
        if not file.filename.lower().endswith('.png'):
            return "Only PNG files are allowed", 400
            
        # Save the uploaded file
        filename = secure_filename(file.filename)
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(input_path)
        
        # Verify file exists and has content
        if not os.path.exists(input_path):
            return "Failed to save uploaded file", 400
        if os.path.getsize(input_path) == 0:
            return "Uploaded file is empty", 400
        
        # Convert to JPG
        output_filename = f"{Path(filename).stem}.jpg"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
        
        # Open and convert
        img = Image.open(input_path)
        img = img.convert('RGB')  # Convert to RGB for JPG
        img.save(output_path, 'JPEG')
        
        # Return the converted file
        return send_file(output_path, as_attachment=True, download_name=output_filename)
        
    except Exception as e:
        return f"Error: {str(e)}", 500
    finally:
        # Clean up temporary files
        try:
            if 'input_path' in locals() and os.path.exists(input_path):
                os.remove(input_path)
            if 'output_path' in locals() and os.path.exists(output_path):
                os.remove(output_path)
        except:
            pass

if __name__ == '__main__':
    app.run(debug=True)
