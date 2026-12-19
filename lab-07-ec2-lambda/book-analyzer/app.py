import logging

from chalice import Chalice

from chalicelib.analyze import analyze_book

#lab06 public bucket
BUCKET = "public-kmd4af"

app = Chalice(app_name="book-analyzer")
# show logger.info lines of analyze.py in CloudWatch
logging.getLogger().setLevel(logging.INFO)


@app.on_s3_event(bucket=BUCKET, events=["s3:ObjectCreated:*"], suffix=".txt") #decorator
def analyze_new_book(event):
    """Analyze a book when it is uploaded to BUCKET."""
    analyze_book(event.bucket, event.key) #using event.bucket so that bucket is the same as the one in the event