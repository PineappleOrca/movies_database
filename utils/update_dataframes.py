import pandas as pd 
import os 
import sqlite3
from utils.classes import WatchStatus, ContentType
import logging
import streamlit as st

logging = logging.getLogger(__name__)

def get_database():
    DB_FOLDER = "database"
    DB_NAME = os.path.join(DB_FOLDER, "movies.db")
    return sqlite3.connect(DB_NAME)    

def fetch_database()->pd.DataFrame:
    """
    Docstring for read_database
    :params: None
    :return: This is a general function which we can use to read in the entire movies database
    :rtype: pandas DataFrame
    """
    conn = get_database()
    query = """
    SELECT * FROM MOVIES;
    """
    return pd.read_sql_query(query, conn)

def update_content_watch_status(content_name: str, watch_status: str)-> None:
    """
    This function takes in two strings , one content name and one watch status and updates the movies.db database depending ont he inputs
    
    :params: content_name, watch_status (str)
    :returns: None
    """
    check_query = "SELECT name FROM sqlite_master WHERE table='table' AND name='movies';"
    query = """
    UPDATE movies
    SET watch_status = ?
    WHERE title = ?
    """
    create_query = '''
                CREATE TABLE IF NOT EXISTS movies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    content_type TEXT,
                    genre TEXT,
                    times_watched INTEGER DEFAULT 1,
                    watch_status TEXT,
                    total_episodes INTEGER DEFAULT 1,
                    episodes_watched INTEGER DEFAULT 1
                )
            '''
    try:
        with get_database() as conn:
            table_exists = conn.execute(check_query).fetchone()
            if not table_exists:
                logging.error("The 'movies' table does not exist! Creating a new one!")
                conn.execute(create_query)
            cursor = conn.execute(query, (watch_status, content_name))      
    except sqlite3.Error as e:
        logging.info(f"An error has occured {e}")        
    else:
        logging.info(f"Successfully Updated {content_name}'s watch_status to {watch_status}!")


def update_content_episode_watched(content_name: str, episodes_watched: int) -> None:
    conn = get_database() # Assuming this connects to the SQLite DB
    cursor = conn.cursor()
    content_name = content_name.strip()
    # 2. Get the current episodes watched and total episodes in ONE query
    select_query = """
    SELECT episodes_watched, total_episodes, watch_status
    FROM movies
    WHERE title = ?
    """
    cursor.execute(select_query, (content_name,))
    result = cursor.fetchone()
    if result is None:
        logging.info(f"Content '{content_name}' not found in the database.")
        conn.close()
        return
    watched, total, status = result
    
    # Optional check: If you only want to update 'Currently Watching' shows
    if status != 'Currently Watching':
        logging.info(f"Content '{content_name}' is not currently being watched ({status}). Update aborted.")
        conn.close()
        return

    new_episodes = watched + episodes_watched
    
    # 4. Decide on the UPDATE query based on completion status
    if new_episodes < total:
        update_query = """
        UPDATE movies 
        SET episodes_watched = ?
        WHERE title = ?
        """
        params = (new_episodes, content_name)
    else:
        # Mark as 'Watched' and set final episode count
        update_query = """
        UPDATE movies 
        SET episodes_watched = ?, watch_status = ?
        WHERE title = ?
        """
        watch_status = 'Watched'
        params = (total, watch_status, content_name) # It's safer to set episodes_watched to 'total' instead of 'new_episodes' in case of overflow

    # 5. Execute the update and commit
    try:
        cursor.execute(update_query, params)
        conn.commit()
        logging.info(f"Successfully updated '{content_name}'. New status: {new_episodes}/{total} episodes watched.")
    except sqlite3.Error as e:
        logging.info(f"An error has occurred: {e}")
        conn.rollback() # Rollback changes if update fails
    finally:
        cursor.close()
        conn.close()

def get_episodes_watched(content_name: str)->int:
    df = fetch_database()
    series = df.loc[df['title'] == content_name, 'episodes_watched']
    if not series.empty:
        return int(series.item())
    return 0

def get_total_episodes(content_name: str)->int:
    df = fetch_database()
    series = df.loc[df['title'] == content_name, 'total_episodes']
    if not series.empty:
        return int(series.item())
    return 0

def update_insert_database()->None:
    """
    This function takes the input from the add_movie page and updates the database accordingly
    This function should 
    1) Add Watched Movies 
    2) Add Movies to Wishlist 
    3) For Series it should accept total episode and episode watched initial values or default to 1
    """
    pass

def move_wish_to_current(content_name: str)->None:
    """
    Docstring for move_wish_to_current
    """
    content_type = get_content_type(content_name)
    query = ""
    status = ''
    if content_type[0] == ContentType.SERIES.value:
        query = """
        UPDATE movies 
        SET watch_status = 'Currently Watching', times_watched = 1
        WHERE title = ? 
        """
        status = WatchStatus.CURRENT.value
    elif content_type[0] == ContentType.MOVIE.value:
        query = """
        UPDATE movies 
        SET watch_status = 'Watched', times_watched = 1, episodes_watched = 1
        WHERE title = ? 
        """ 
        status = WatchStatus.WATCHED.value
    conn = get_database()
    params = (content_name,)
    try:
        conn.execute(query, params)
        conn.commit()
        logging.info(f"Successfully updated '{content_name}'. New status: {status}!")
    except sqlite3.Error as e:
        logging.error(f"An error has occurred: {e}")
        conn.rollback() # Rollback changes if update fails
    finally:
        conn.close()

def get_content_type(movie_name: str)->None:
    """
    :returns: contents type as a string
    :rtype: str
    """
    conn = get_database()
    query = "SELECT content_type FROM movies WHERE title = ?"
    df = pd.read_sql_query(query, conn, params=(movie_name,))
    return df['content_type'].tolist()

def edit_wish_list(content_name: str) -> None:
    '''
    :params: content_name, name of the title to be removed from the wish list, action to be performed ont he content_title
    :returns: None
    :rtype: None
    '''
    if not check_content_status(content_name):
        logging.info("Please pick a valid title from the wish list!")
    try:
        with get_database() as conn:
            cursor = conn.cursor()
            query = '''DELETE FROM movies WHERE title = ?'''
            cursor.execute(query, (content_name,))
            conn.commit()
    except Exception as e:
        logging.error(f"Unexpected Error found: {e}")
    else:
        logging.info(f"{content_name} has been removed from the database successfully!")

def check_content_status(content_name: str) -> bool:
    '''
    :params: content_name (str)
    :returns: returns a boolean value checking to see if the content type has status Want to Watch since we dont want to remove things otherwise.
    :rtype: bool
    '''
    try: 
        conn = get_database()
        query = "SELECT watch_status FROM movies WHERE title = ?"
        df = pd.read_sql_query(query, conn, params=(content_name,))
        if df['watch_status'].tolist()[0] == WatchStatus.WISH.value:
            return True
    except Exception as e:
        logging.error(f"Unexpected Error occurred: {e}")
    else:
        return False
    