""""""

from shared_config import *
from secondary_methods import (
    convert_track_type
)
import duckdb_access as duck

queue_keep_alive: bool = True
def queue_thread(queue: TrackQueue):
    """"""
    while queue_keep_alive:
        pass





if __name__ == '__main__':
    """"""

    queue_ = TrackQueue()
    # x = threading.Thread(target=queue_thread, args=(queue_,))
    # x.start()



