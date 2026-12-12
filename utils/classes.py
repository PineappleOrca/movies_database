from enum import Enum

class ContentType(Enum):
    MOVIE = 'Movie'
    SERIES = 'Series'
    BOOK = 'Book'

class MovieGenre(Enum):
    HORROR = 'Horror'
    ANIMATION = 'Animation'
    OTHER = 'Other'
    THRILLER = 'Thriller'
    COMEDY = 'Comedy'
    ROMANCE = 'Romance'
    ACTION = 'Action'
    SCIFI = 'Sci-Fi'
    HISTORICAL = 'Historical'
    DRAMA = 'Drama'
 
class SeriesGenre(Enum):
    ANIME = 'Anime'
    COMEDY = 'Comedy'
    OTHER = 'Other'
    DOCUMENTARY = 'Documentary'
    DRAMA = 'Drama'
    THRILLER = 'Thriller'

class BookGenre(Enum):
    THRILLER = 'Thriller'
    ROMANCE = 'Romance'
    MYSTERY = 'Mystery'

class WatchStatus(Enum):
    CURRENT = 'Currently Watching'
    WATCHED = 'Watched'
    WISH = 'Want To Watch'
    DROP = 'Dropped'