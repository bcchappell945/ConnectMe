from flask import Flask, request, render_template, render_template_string, redirect, session, jsonify, url_for, send_file
import sqlite3
import os
from datetime import datetime
import json
import io
import random
import xml.etree.ElementTree as ET
import pickle
import time

app = Flask(__name__)
app.secret_key = "supersecret"
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024

# Initialize database
def init_db():
    try:
        os.remove('connectme.db')
    except:
        pass
    
    os.makedirs('static/uploads', exist_ok=True)
    
    with sqlite3.connect('connectme.db') as conn:
        c = conn.cursor()
        
        c.execute('DROP TABLE IF EXISTS comments')
        c.execute('DROP TABLE IF EXISTS likes')
        c.execute('DROP TABLE IF EXISTS connections')
        c.execute('DROP TABLE IF EXISTS posts')
        c.execute('DROP TABLE IF EXISTS user')
        c.execute('''
            CREATE TABLE user (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                bio TEXT,
                api_key TEXT,
                profile_views INTEGER DEFAULT 0,
                profile_photo TEXT,
                background_photo TEXT
            )
        ''')
        
        c.execute('''
            CREATE TABLE posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                content TEXT,
                image_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                likes_count INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES user (id)
            )
        ''')
        
        c.execute('''
            CREATE TABLE likes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                post_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES user (id),
                FOREIGN KEY (post_id) REFERENCES posts (id),
                UNIQUE(user_id, post_id)
            )
        ''')
        
        c.execute('''
            CREATE TABLE comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                post_id INTEGER,
                content TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES user (id),
                FOREIGN KEY (post_id) REFERENCES posts (id)
            )
        ''')
        
        c.execute('''
            CREATE TABLE connections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                connected_user_id INTEGER,
                status TEXT,
                FOREIGN KEY (user_id) REFERENCES user (id),
                FOREIGN KEY (connected_user_id) REFERENCES user (id),
                UNIQUE(user_id, connected_user_id)
            )
        ''')
        
        import hashlib
        import secrets
        c.execute("INSERT INTO user (username, password, bio, api_key, profile_views) VALUES (?, ?, ?, ?, ?)",
                  ('root', 'root', 'Default administrator account', secrets.token_hex(16), 0))
        
        conn.commit()
    conn.commit()
    conn.close()

@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('connectme.db')
    c = conn.cursor()
    
    search = request.args.get('search', '')
    sort = request.args.get('sort', 'created_at')
    
    if search:
        query = f"""
            SELECT posts.id, posts.user_id, posts.content, posts.image_path, 
                   posts.created_at, posts.likes_count, user.username, user.profile_photo
            FROM posts 
            JOIN user ON posts.user_id = user.id 
            WHERE posts.content LIKE '%{search}%'
            OR user.username LIKE '%{search}%'
            ORDER BY {sort} DESC
        """
    else:
        query = f"""
            SELECT posts.id, posts.user_id, posts.content, posts.image_path, 
                   posts.created_at, posts.likes_count, user.username, user.profile_photo
            FROM posts 
            JOIN user ON posts.user_id = user.id 
            ORDER BY {sort} DESC
        """
    posts = c.execute(query).fetchall()
    
    # Convert to list of dictionaries
    formatted_posts = []
    for post in posts:
        profile_photo_path = f'uploads/{post[7]}' if post[7] else 'images/default-avatar.jpg'
        formatted_posts.append({
            'id': post[0],
            'user_id': post[1],
            'content': post[2],
            'image_path': post[3],
            'created_at': post[4],
            'likes_count': post[5],
            'username': post[6],
            'profile_photo_path': profile_photo_path
        })
    
    conn.close()
    return render_template('feed.html', posts=formatted_posts)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        query = f"SELECT * FROM user WHERE username = '{username}' AND password = '{password}'"
        conn = sqlite3.connect('connectme.db')
        cursor = conn.cursor()
        user = cursor.execute(query).fetchone()
        
        if user:
            session['user_id'] = user[0]
            return redirect(url_for('index'))
        
    return render_template('login.html')

@app.route('/search/users')
def search_users():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    query = request.args.get('query', '')
    users = []
    
    if query:
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        search_query = f"""
            SELECT id, username, bio
            FROM user 
            WHERE username LIKE '%{query}%' 
            OR bio LIKE '%{query}%'
            AND id != {session['user_id']}
        """
        
        results = c.execute(search_query).fetchall()
        
        # Format results with connection status
        for user in results:
            user_id = user[0]
            
            # Check if current user is connected to this user
            is_connected = False
            connection_check = c.execute(f"""
                SELECT * FROM connections 
                WHERE (user_id = {session['user_id']} AND connected_user_id = {user_id})
                OR (user_id = {user_id} AND connected_user_id = {session['user_id']})
            """).fetchone()
            is_connected = connection_check is not None
            
            users.append({
                'id': user_id,
                'username': user[1],
                'bio': user[2],
                'is_connected': is_connected
            })
        
        conn.close()
    
    return render_template('search_users.html', users=users)

@app.route('/profile')
def profile():
    user_id = request.args.get('id')
    
    if not user_id:
        if 'user_id' in session:
            user_id = session['user_id']
        else:
            return redirect(url_for('login'))
    
    try:
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        user = c.execute(f"SELECT id, username, bio, profile_views, profile_photo, background_photo, api_key FROM user WHERE id = {user_id}").fetchone()
        
        if not user:
            conn.close()
            return "User not found", 404
        
        c.execute(f"UPDATE user SET profile_views = profile_views + 1 WHERE id = {user_id}")
        conn.commit()
        
        posts = c.execute(f"""
            SELECT posts.id, posts.user_id, posts.content, posts.image_path, posts.created_at, posts.likes_count, user.username, user.profile_photo
            FROM posts
            JOIN user ON posts.user_id = user.id
            WHERE posts.user_id = {user_id}
            ORDER BY posts.created_at DESC
        """).fetchall()
        
        connections = c.execute(f"""
            SELECT DISTINCT user.id, user.username, user.profile_photo
            FROM connections
            JOIN user ON (
                (connections.connected_user_id = user.id AND connections.user_id = {user_id})
                OR (connections.user_id = user.id AND connections.connected_user_id = {user_id})
            )
            WHERE connections.user_id = {user_id} OR connections.connected_user_id = {user_id}
        """).fetchall()
        
        # Check if current user is connected to viewed user
        is_connected = False
        if 'user_id' in session and session['user_id'] != user[0]:
            connection_check = c.execute(f"""
                SELECT * FROM connections 
                WHERE (user_id = {session['user_id']} AND connected_user_id = {user_id})
                OR (user_id = {user_id} AND connected_user_id = {session['user_id']})
            """).fetchone()
            is_connected = connection_check is not None
        else:
            is_connected = False
        
        conn.close()
        
        formatted_posts = []
        for post in posts:
            profile_photo_path_post = f'uploads/{post[7]}' if post[7] else 'images/default-avatar.jpg'
            formatted_posts.append({
                'id': post[0],
                'user_id': post[1],
                'content': post[2],
                'image_path': post[3],
                'created_at': post[4],
                'likes_count': post[5],
                'username': post[6],
                'profile_photo_path': profile_photo_path_post
            })
        
        formatted_connections = []
        for conn_data in connections:
            profile_photo = f'uploads/{conn_data[2]}' if conn_data[2] else 'images/default-avatar.jpg'
            formatted_connections.append({
                'user_id': conn_data[0],
                'username': conn_data[1],
                'profile_photo_path': profile_photo
            })
        
        is_own_profile = 'user_id' in session and session['user_id'] == user[0]
        
        profile_photo_path = f'uploads/{user[4]}' if user[4] else 'images/default-avatar.jpg'
        background_photo_path = f'uploads/{user[5]}' if user[5] else None
        
        return render_template('profile.html',
                             user={'id': user[0], 'username': user[1], 'bio': user[2]},
                             posts=formatted_posts,
                             connections=formatted_connections,
                             post_count=len(formatted_posts),
                             connection_count=len(formatted_connections),
                             profile_views=user[3],
                             profile_photo_path=profile_photo_path,
                             background_photo_path=background_photo_path,
                             is_own_profile=is_own_profile,
                             is_connected=is_connected,
                             api_key=user[6])
    except Exception as e:
        print(f"Error in profile route: {str(e)}")
        return f"Error loading profile: {str(e)}", 500

@app.route('/api/users/<int:user_id>/upload-photo', methods=['POST'])
def upload_profile_photo(user_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        filename = f"profile_{user_id}_{datetime.now().timestamp()}.jpg"
        filepath = os.path.join('static/uploads', filename)
        
        file.save(filepath)
        
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        c.execute("UPDATE user SET profile_photo = ? WHERE id = ?", (filename, user_id))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'photo_path': f'uploads/{filename}'})
    except Exception as e:
        print(f"Error uploading profile photo: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/users/<int:user_id>/upload-background', methods=['POST'])
def upload_background_photo(user_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        filename = f"background_{user_id}_{datetime.now().timestamp()}.jpg"
        filepath = os.path.join('static/uploads', filename)
        
        file.save(filepath)
        
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        c.execute("UPDATE user SET background_photo = ? WHERE id = ?", (filename, user_id))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'photo_path': f'uploads/{filename}'})
    except Exception as e:
        print(f"Error uploading background photo: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/create_post', methods=['POST'])
def create_post():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        content = request.form.get('content', '').strip()
        
        if not content:
            return redirect(url_for('index'))
        
        image_path = None
        
        if 'file' in request.files:
            file = request.files['file']
            if file.filename:
                filename = file.filename
                file.save(os.path.join('static', 'uploads', filename))
                image_path = filename
        
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        c.execute("""
            INSERT INTO posts (user_id, content, image_path) 
            VALUES (?, ?, ?)
        """, (session['user_id'], content, image_path))
        conn.commit()
        conn.close()
        
        return redirect(url_for('index'))
    except Exception as e:
        print(f"Error creating post: {str(e)}")
        import traceback
        traceback.print_exc()
        return redirect(url_for('index'))

@app.route('/api/user/<int:user_id>/delete', methods=['GET'])
def delete_user(user_id):
    if 'user_id' in session:
        conn = sqlite3.connect('connectme.db')
        cursor = conn.cursor()
        cursor.execute(f"DELETE FROM user WHERE id = {user_id}")
        conn.commit()
        return "User deleted"
    return "Unauthorized"

@app.route('/backup')
def backup_db():
    os.system(f"sqlite3 connectme.db .dump > /tmp/backup_{request.args.get('date')}.sql")
    return "Backup created"

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        bio = request.form.get('bio', '')
        api_key = f"sk_live_{os.urandom(24).hex()}"
        
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        existing_user = c.execute('SELECT id FROM user WHERE username = ?', (username,)).fetchone()
        
        if existing_user:
            conn.close()
            return render_template('register.html', error='Username already exists. Try another one.')
        
        try:
            c.execute('INSERT INTO user (username, password, bio, api_key) VALUES (?, ?, ?, ?)', 
                     (username, password, bio, api_key))
            conn.commit()
            conn.close()
            return render_template('register.html', success='Registration successful! Please login.')
        except Exception as e:
            conn.close()
            # Generic error that doesn't reveal username existence
            return render_template('register.html', error='Registration failed. Please try again.')
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect('/login')

@app.route('/dashboard')
def dashboard():
    # Redirect dashboard to feed
    return redirect(url_for('index'))

@app.route('/api/docs')
def api_docs():
    """Display API documentation"""
    return render_template('api_docs.html')

@app.route('/api/posts/<int:post_id>/like', methods=['POST'])
def like_post(post_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        post = c.execute(f"SELECT id FROM posts WHERE id = {post_id}").fetchone()
        if not post:
            conn.close()
            return jsonify({'error': 'Post not found'}), 404
        
        query = f"SELECT id FROM likes WHERE user_id = {session['user_id']} AND post_id = {post_id}"
        existing_like = c.execute(query).fetchone()
        
        if existing_like:
            c.execute(f"DELETE FROM likes WHERE id = {existing_like[0]}")
            c.execute(f"UPDATE posts SET likes_count = likes_count - 1 WHERE id = {post_id}")
            liked = False
        else:
            try:
                c.execute(f"INSERT INTO likes (user_id, post_id) VALUES ({session['user_id']}, {post_id})")
                c.execute(f"UPDATE posts SET likes_count = likes_count + 1 WHERE id = {post_id}")
                liked = True
            except sqlite3.IntegrityError:
                conn.rollback()
                liked = True
        
        conn.commit()
        
        likes_count = c.execute(f"SELECT likes_count FROM posts WHERE id = {post_id}").fetchone()[0]
        
        conn.close()
        return jsonify({'liked': liked, 'likes_count': likes_count})
    except Exception as e:
        print(f"Error in like_post: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/connections/<int:user_id>', methods=['POST', 'DELETE'])
def manage_connection(user_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        if request.method == 'POST':
            try:
                c.execute(f"""
                    INSERT INTO connections (user_id, connected_user_id, status)
                    VALUES ({session['user_id']}, {user_id}, 'connected')
                """)
                conn.commit()
                status = 'connected'
            except sqlite3.IntegrityError:
                status = 'already_connected'
        else:
            c.execute(f"""
                DELETE FROM connections 
                WHERE user_id = {session['user_id']} 
                AND connected_user_id = {user_id}
            """)
            conn.commit()
            status = 'disconnected'
        
        conn.close()
        return jsonify({'status': status})
    except Exception as e:
        print(f"Error in manage_connection: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/posts/<int:post_id>/comments', methods=['GET', 'POST'])
def post_comments(post_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        post = c.execute(f"SELECT id FROM posts WHERE id = {post_id}").fetchone()
        if not post:
            conn.close()
            return jsonify({'error': 'Post not found'}), 404
        
        if request.method == 'POST':
            try:
                content = request.json.get('content', '').strip()
                
                if content:
                    query = f"""
                        INSERT INTO comments (user_id, post_id, content)
                        VALUES ({session['user_id']}, {post_id}, '{content}')
                    """
                    c.execute(query)
                    conn.commit()
            except Exception as e:
                print(f"Error posting comment: {str(e)}")
                return jsonify({'error': 'Error posting comment'}), 500
        
        query = f"""
            SELECT comments.*, user.username
            FROM comments 
            JOIN user ON comments.user_id = user.id
            WHERE post_id = {post_id}
            ORDER BY comments.created_at DESC
        """
        comments = c.execute(query).fetchall()
        
        formatted_comments = [{
            'id': comment[0],
            'user_id': comment[1],
            'content': comment[3],
            'created_at': comment[4],
            'username': comment[5]
        } for comment in comments]
        
        conn.close()
        return jsonify(formatted_comments)
    except Exception as e:
        print(f"Error in post_comments: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

# ============= REST API ENDPOINTS =============

@app.route('/api/users', methods=['GET'])
def api_get_users():
    try:
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        users = c.execute("SELECT id, username, bio, profile_views FROM user").fetchall()
        
        result = []
        for user in users:
            result.append({
                'id': user[0],
                'username': user[1],
                'bio': user[2],
                'views': user[3]
            })
        
        conn.close()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/users/<int:user_id>', methods=['GET'])
def api_get_user(user_id):
    try:
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        user = c.execute(f"SELECT id, username, bio, profile_views, api_key FROM user WHERE id = {user_id}").fetchone()
        
        if not user:
            conn.close()
            return jsonify({'error': 'User not found'}), 404
        
        conn.close()
        return jsonify({
            'id': user[0],
            'username': user[1],
            'bio': user[2],
            'views': user[3],
            'api_key': user[4]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/users/<int:user_id>/update', methods=['POST'])
def api_update_profile(user_id=None):
    try:
        if not user_id and 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        if not user_id:
            user_id = session['user_id']
        
        bio = request.form.get('bio', request.json.get('bio', '') if request.is_json else '')
        
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        user = c.execute("SELECT username FROM user WHERE id = ?", (user_id,)).fetchone()
        
        if user:
            username = user[0]
            
            try:
                bio_rendered = render_template_string(bio, username=username)
            except:
                bio_rendered = bio
            
            for key in request.form.keys():
                if key in ['bio', 'username', 'password', 'api_key']:
                    c.execute(f"UPDATE user SET {key} = ? WHERE id = ?", 
                             (request.form.get(key), user_id))
            
            conn.commit()
            conn.close()
            
            return jsonify({'status': 'updated', 'bio_preview': bio_rendered})
        else:
            conn.close()
            return jsonify({'error': 'User not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/users/preview-bio', methods=['POST'])
def preview_bio():
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        bio_template = request.form.get('bio', '')
        
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        user = c.execute("SELECT username FROM user WHERE id = ?", (session['user_id'],)).fetchone()
        conn.close()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        username = user[0]
        
        try:
            preview = render_template_string(bio_template, username=username)
        except Exception as e:
            preview = f"Template error: {str(e)}"
        
        return jsonify({'preview': preview})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/request-password-reset', methods=['POST'])
def request_password_reset():
    try:
        username = request.form.get('username', '')
        
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        user = c.execute("SELECT id FROM user WHERE username = ?", (username,)).fetchone()
        conn.close()
        
        if not user:
            return jsonify({'error': 'Username not found'}), 404
        
        user_id = user[0]
        
        reset_token = str(random.randint(100000, 999999))
        
        return jsonify({
            'message': 'Password reset token sent',
            'token': reset_token,
            'user_id': user_id
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/reset-password', methods=['POST'])
def reset_password():
    try:
        user_id = request.form.get('user_id', '')
        token = request.form.get('token', '')
        new_password = request.form.get('new_password', '')
        
        valid_token = str(random.randint(100000, 999999))
        
        if token == valid_token:
            is_valid = True
        else:
            is_valid = False
        
        import time
        time.sleep(0.001 * len(token))
        
        if is_valid:
            conn = sqlite3.connect('connectme.db')
            c = conn.cursor()
            c.execute("UPDATE user SET password = ? WHERE id = ?", (new_password, user_id))
            conn.commit()
            conn.close()
            
            return jsonify({'status': 'Password reset successful'})
        else:
            return jsonify({'error': 'Invalid token'}), 401
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/posts', methods=['GET'])
def api_get_posts():
    try:
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        posts = c.execute("""
            SELECT posts.id, posts.user_id, posts.content, posts.image_path, 
                   posts.created_at, posts.likes_count, user.username
            FROM posts
            JOIN user ON posts.user_id = user.id
            ORDER BY posts.created_at DESC
        """).fetchall()
        
        result = []
        for post in posts:
            result.append({
                'id': post[0],
                'user_id': post[1],
                'content': post[2],
                'image': post[3],
                'created_at': post[4],
                'likes': post[5],
                'author': post[6]
            })
        
        conn.close()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/posts/<int:post_id>', methods=['GET'])
def api_get_post(post_id):
    try:
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        post = c.execute(f"""
            SELECT posts.id, posts.user_id, posts.content, posts.image_path,
                   posts.created_at, posts.likes_count, user.username, user.bio
            FROM posts
            JOIN user ON posts.user_id = user.id
            WHERE posts.id = {post_id}
        """).fetchone()
        
        if not post:
            conn.close()
            return jsonify({'error': 'Post not found'}), 404
        
        conn.close()
        return jsonify({
            'id': post[0],
            'user_id': post[1],
            'content': post[2],
            'image': post[3],
            'created_at': post[4],
            'likes': post[5],
            'author': post[6],
            'author_bio': post[7]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/posts/<int:post_id>/delete', methods=['GET', 'POST', 'DELETE'])
def api_delete_post(post_id):
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        c.execute(f"DELETE FROM posts WHERE id = {post_id}")
        conn.commit()
        conn.close()
        
        return jsonify({'status': 'deleted'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/search', methods=['GET'])
def api_search():
    try:
        query = request.args.get('q', '')
        
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        results = c.execute(f"""
            SELECT posts.id, posts.user_id, posts.content, posts.created_at, user.username
            FROM posts
            JOIN user ON posts.user_id = user.id
            WHERE posts.content LIKE '%{query}%' OR user.username LIKE '%{query}%'
            ORDER BY posts.created_at DESC
        """).fetchall()
        
        formatted = []
        for result in results:
            formatted.append({
                'id': result[0],
                'user_id': result[1],
                'content': result[2],
                'created_at': result[3],
                'author': result[4]
            })
        
        conn.close()
        return jsonify(formatted)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/users/<int:user_id>/posts', methods=['GET'])
def api_user_posts(user_id):
    try:
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        posts = c.execute(f"""
            SELECT id, user_id, content, image_path, created_at, likes_count
            FROM posts
            WHERE user_id = {user_id}
            ORDER BY created_at DESC
        """).fetchall()
        
        result = []
        for post in posts:
            result.append({
                'id': post[0],
                'user_id': post[1],
                'content': post[2],
                'image': post[3],
                'created_at': post[4],
                'likes': post[5]
            })
        
        conn.close()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def api_stats():
    try:
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        user_count = c.execute("SELECT COUNT(*) FROM user").fetchone()[0]
        post_count = c.execute("SELECT COUNT(*) FROM posts").fetchone()[0]
        comment_count = c.execute("SELECT COUNT(*) FROM comments").fetchone()[0]
        connection_count = c.execute("SELECT COUNT(*) FROM connections").fetchone()[0]
        
        total_likes = c.execute("SELECT SUM(likes_count) FROM posts").fetchone()[0] or 0
        
        conn.close()
        return jsonify({
            'users': user_count,
            'posts': post_count,
            'comments': comment_count,
            'connections': connection_count,
            'likes': total_likes,
            'db_version': sqlite3.version
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export', methods=['GET'])
def api_export_data():
    try:
        user_id = request.args.get('user_id')
        
        if not user_id:
            user_id = session.get('user_id')
        
        if not user_id:
            return jsonify({'error': 'Unauthorized'}), 401
        
        export_format = request.args.get('format', 'json')
        
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        user = c.execute(f"SELECT * FROM user WHERE id = {user_id}").fetchone()
        posts = c.execute(f"SELECT * FROM posts WHERE user_id = {user_id}").fetchall()
        comments = c.execute(f"SELECT * FROM comments WHERE user_id = {user_id}").fetchall()
        
        if not user:
            conn.close()
            return jsonify({'error': 'User not found'}), 404
        
        data = {
            'user': {
                'id': user[0],
                'username': user[1],
                'password': user[2],
                'bio': user[3],
                'api_key': user[4]
            },
            'posts': [dict(zip(['id', 'user_id', 'content', 'image', 'created_at', 'likes'], p[:6])) for p in posts],
            'comments': [dict(zip(['id', 'user_id', 'post_id', 'content', 'created_at'], c[:5])) for c in comments]
        }
        
        conn.close()
        
        if export_format != 'json':
            try:
                filepath = os.path.join('static', export_format)
                if os.path.exists(filepath):
                    return send_file(filepath, as_attachment=True)
                else:
                    return jsonify({'error': 'Format not found'}), 404
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/import-profile-data', methods=['POST'])
def import_profile_data():
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        try:
            tree = ET.parse(file)
            root = tree.getroot()
            
            username = root.find('username')
            bio = root.find('bio')
            
            conn = sqlite3.connect('connectme.db')
            c = conn.cursor()
            
            if username is not None and username.text:
                c.execute("UPDATE user SET username = ? WHERE id = ?", 
                         (username.text, session['user_id']))
            if bio is not None and bio.text:
                c.execute("UPDATE user SET bio = ? WHERE id = ?", 
                         (bio.text, session['user_id']))
            
            conn.commit()
            conn.close()
            
            return jsonify({
                'status': 'Profile imported successfully'
            })
        except ET.ParseError as e:
            return jsonify({'error': f'Invalid XML: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export-profile-xml', methods=['GET'])
def export_profile_xml():
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        user = c.execute("SELECT username, bio FROM user WHERE id = ?", 
                        (session['user_id'],)).fetchone()
        conn.close()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        xml_data = f"""<?xml version="1.0" encoding="UTF-8"?>
<profile>
    <username>{user[0]}</username>
    <bio>{user[1] or ''}</bio>
</profile>"""
        
        return xml_data, 200, {
            'Content-Type': 'application/xml',
            'Content-Disposition': 'attachment; filename=profile.xml'
        }
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/reset', methods=['GET', 'POST'])
def api_admin_reset():
    try:
        init_db()
        return jsonify({'status': 'Database reset successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download', methods=['GET'])
def download_file():
    try:
        filename = request.args.get('file', '')
        
        if not filename:
            return "No file specified", 400
        
        filepath = os.path.join('static/uploads', filename)
        
        if not os.path.exists(filepath):
            return "File not found", 404
        
        return send_file(filepath, as_attachment=True)
    except Exception as e:
        return f"Error: {str(e)}", 500

@app.route('/redirect')
def open_redirect():
    try:
        url = request.args.get('url', '/')
        
        return redirect(url)
    except Exception as e:
        return f"Error: {str(e)}", 500

@app.route('/api/generate-weak-token', methods=['GET', 'POST'])
def generate_weak_token():
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        weak_token_1 = str(random.randint(100000, 999999))
        
        weak_token_2 = ''.join(random.choices('0123456789abcdef', k=32))
        
        weak_token_3 = ''.join(random.choice('abcdefghijklmnopqrstuvwxyz0123456789') for _ in range(16))
        
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        c.execute("UPDATE user SET api_key = ? WHERE id = ?", (weak_token_2, session['user_id']))
        conn.commit()
        conn.close()
        
        return jsonify({
            'weak_token_6_digit': weak_token_1,
            'weak_token_hex': weak_token_2, 
            'weak_token_alphanumeric': weak_token_3
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/import-profile-xml', methods=['GET', 'POST'])
def import_xml_profile():
    if request.method == 'GET':
        return jsonify({
            'info': 'POST XML file to import profile',
            'example': '<?xml version="1.0"?><profile><username>newname</username><bio>newbio</bio></profile>'
        })
    
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        if 'file' not in request.files:
            return jsonify({'error': 'No XML file provided'}), 400
        
        xml_file = request.files['file']
        
        try:
            tree = ET.parse(xml_file)
            root = tree.getroot()
            
            username = root.find('username').text if root.find('username') is not None else None
            bio = root.find('bio').text if root.find('bio') is not None else None
            
            conn = sqlite3.connect('connectme.db')
            c = conn.cursor()
            
            if username:
                c.execute("UPDATE user SET username = ? WHERE id = ?", (username, session['user_id']))
            if bio:
                c.execute("UPDATE user SET bio = ? WHERE id = ?", (bio, session['user_id']))
            
            conn.commit()
            conn.close()
            
            return jsonify({
                'status': 'Profile updated from XML',
                'username': username,
                'bio': bio
            })
        except ET.ParseError as e:
            return jsonify({'error': f'Invalid XML: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/system-info', methods=['GET'])
def get_system_info():
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        info_type = request.args.get('type', 'date')
        
        result = os.popen(f"echo 'System Info:' && {info_type}").read()
        
        return jsonify({
            'command': info_type,
            'result': result
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/import-settings', methods=['POST'])
def import_settings():
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        file_data = file.read()
        
        try:
            settings = pickle.loads(file_data)
            
            if isinstance(settings, dict):
                return jsonify({
                    'status': 'Settings imported',
                    'settings': str(settings)
                })
            else:
                return jsonify({'error': 'Invalid settings format'}), 400
        except pickle.UnpicklingError as e:
            return jsonify({'error': f'Failed to parse settings: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/bulk-update-profile', methods=['POST'])
def bulk_update_profile():
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        user_id = session['user_id']
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        
        c.execute("PRAGMA table_info(user)")
        columns = [col[1] for col in c.fetchall()]
        
        for key, value in request.form.items():
            if key in columns:
                c.execute(f"UPDATE user SET {key} = ? WHERE id = ?", (value, user_id))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'status': 'Profile updated'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/verify-password', methods=['POST'])
def verify_password():
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        provided_password = request.form.get('password', '')
        
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        user = c.execute("SELECT password FROM user WHERE id = ?", (session['user_id'],)).fetchone()
        conn.close()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        actual_password = user[0]
        
        if provided_password == actual_password:
            is_valid = True
        else:
            is_valid = False
        
        import time
        time.sleep(0.01 * len(provided_password))
        
        return jsonify({
            'valid': is_valid
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/system-health', methods=['GET'])
def system_health():
    try:
        info_type = request.args.get('type', 'status')
        
        allowed = ['status', 'memory', 'diskspace', 'processes']
        
        if info_type == 'status':
            result = 'System running normally'
        elif info_type == 'memory' or info_type in allowed:
            result = f'System info for: {info_type}'
        else:
            result = os.popen(f"echo Info type: {info_type}").read()
        
        return jsonify({
            'info_type': info_type,
            'data': result
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/backup-profile', methods=['GET', 'POST'])
def backup_profile():
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        conn = sqlite3.connect('connectme.db')
        c = conn.cursor()
        user = c.execute("SELECT id, username, bio, api_key FROM user WHERE id = ?", 
                        (session['user_id'],)).fetchone()
        posts = c.execute("SELECT id, content FROM posts WHERE user_id = ?", 
                         (session['user_id'],)).fetchall()
        conn.close()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        backup_data = {
            'user': {
                'id': user[0],
                'username': user[1],
                'bio': user[2],
                'api_key': user[3]
            },
            'posts': [{'id': p[0], 'content': p[1]} for p in posts]
        }
        
        pickled_data = pickle.dumps(backup_data)
        
        return pickled_data, 200, {
            'Content-Type': 'application/octet-stream',
            'Content-Disposition': 'attachment; filename=profile_backup.pkl'
        }
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/restore-profile', methods=['POST'])
def restore_profile():
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        if 'file' not in request.files:
            return jsonify({'error': 'No backup file provided'}), 400
        
        file = request.files['file']
        file_data = file.read()
        
        try:
            backup_data = pickle.loads(file_data)
            
            if isinstance(backup_data, dict) and 'user' in backup_data:
                return jsonify({
                    'status': 'Backup restored',
                    'data': str(backup_data)
                })
            else:
                return jsonify({'error': 'Invalid backup format'}), 400
        except pickle.UnpicklingError as e:
            return jsonify({'error': f'Failed to restore backup: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True)