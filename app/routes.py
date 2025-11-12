from flask import *
from app.utils import *
from app.visualization import *
from app.model import *
import pandas as pd
from werkzeug.security import generate_password_hash
from flask_sqlalchemy import SQLAlchemy
from flask_login import *
import os
from pathlib import Path
from io import *

SAVE_DIR = Path('D:\\Data_Visual\\app\\static\\visualizations')
os.makedirs(SAVE_DIR, exist_ok=True)
main = Blueprint('main', __name__)
global file_path

class user:
    id = db.Column(db.Integer, primary_key=True)
    email=db.Column(db.String(256), nullable=False)
    password_hash=db.Column(db.String(256), nullable=False)

@main.route('/')
def index():
    return render_template('index.html')


#CSV FILE SUBMISSION ROUTE-----------------------------------------------------------
@main.route('/csv-file-upload')
def csv_html():
    session.pop('table_html', None)
    return render_template('CSV_submit.html')
@main.route('/csvfile', methods=['POST'])
def csv_file():
    try:
        if 'dv' in session:
            # Use stored CSV data from session
            csv_content = session['dv']
            df = pd.read_csv(io.StringIO(csv_content))
        else:
            # Handle new file upload
            if 'File' not in request.files:
                return "No file part in the request."
            
            FILE = request.files.get('File')
            if FILE.filename == '':
                return "No file selected."
                
            csv_content = FILE.read().decode('utf-8').strip()
            if not csv_content:
                return "Uploaded file is empty."
                
            df = pd.read_csv(io.StringIO(csv_content))
            session['dv'] = df.to_csv(index=False)

        g_type = request.form.get('graph_type', '')
        pie_col = request.form.get('pie_column', None)
        plot_url = Visualizer.csv_plot(df, g_type, pie_col)
        
        table = df.to_html(classes='table table-bordered', index=False)
        table = table.replace('<table', '<table contenteditable="true"', 1)
        
        return render_template('visualized.html', plot_url=plot_url, table=table, g_type=g_type)
    except Exception as e:
        print("Error: ", e)
        return f"Error: {str(e)}"


# Add to routes.py
@main.route('/update-graph', methods=['POST'])
def update_graph():
    try:
        table_data = request.json['tableData']
        df = pd.DataFrame(table_data)
        
        g_type = request.json.get('graphType', 'Bar')
        pie_col = request.json.get('pieColumn')
        
        plot_url = Visualizer.csv_plot(df, g_type, pie_col)
        session['dv'] = df.to_csv(index=False)
        
        return jsonify({
            'success': True,
            'plot_url': plot_url
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    

@main.route("/download_image")
def download():
    file_path = session.get('file_path')
    return send_file(file_path)



# login route-------------------------------------------------------------
@main.route("/login_page")
def login_page():
    return render_template("login.html")


@main.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered')
            return redirect(url_for('main.register'))
        
        # Create new user
        new_user = User(
            username=username, 
            email=email
        )
        new_user.set_password(password)
        
        try:
            db.session.add(new_user)
            db.session.commit()
            flash('Registration successful!')
            return redirect(url_for('main.login'))
        except Exception as e:
            db.session.rollback()
            flash(f'Registration failed: {str(e)}')
            return redirect(url_for('main.register'))
    
    return render_template('register.html')

@main.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash('Login successful!')
            return redirect(url_for('main.index'))
        else:
            flash('Invalid email or password')
    
    return render_template('login.html')

@main.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.')
    return redirect(url_for('main.index'))


from datetime import datetime

@main.route('/save_visualization', methods=['POST'])
@login_required
def save_visualization():
    try:
        plot_url = request.form.get('plot_url')
        current_table_data = session.get('dv')
        
        if not plot_url:
            flash('No plot data provided', 'error')
            return redirect(url_for('main.csv_html'))
        
        user_folder = SAVE_DIR / str(current_user.id)
        user_folder.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        auto_title = f"Visualization_{timestamp}"
        file_path = user_folder / f"{current_user.id}_{auto_title}.png"

        if ',' in plot_url:
            plot_url = plot_url.split(',')[1]
            
        new_visual = Visualization_db(user_id=current_user.id, title=auto_title, file_path=str(file_path))
        db.session.add(new_visual)
        db.session.commit()

        flash('Visualization saved successfully!', 'success')
        return send_file(str(file_path), mimetype='image/png', as_attachment=True, download_name=f"{auto_title}.png")
    
    except Exception as e:
        flash(f'Error saving visualization: {str(e)}', 'error')
        return redirect(url_for('main.csv_html'))


@main.route("/visualized")
def visualized():
    return render_template('visualized.html')



@main.route("/dashoard")
def dash():
    return render_template('dashboard1.html')

