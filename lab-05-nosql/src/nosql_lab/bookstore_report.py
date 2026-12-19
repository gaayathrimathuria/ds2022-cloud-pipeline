#!/usr/bin/env python3

import pymongo
import os
import logging

logging.basicConfig(level=logging.INFO)

MONGODB_ATLAS_URL = os.getenv("MONGODB_ATLAS_URL")
MONGODB_ATLAS_USER = os.getenv("MONGODB_ATLAS_USER")
MONGODB_ATLAS_PWD = os.getenv("MONGODB_ATLAS_PWD")

def main():
    """ Connect to MongoDB Atlas cluster to print a report of each author in list ['author_001', 'author_004'].
    Prints length of list, author name, and title + publication year of books authored before disconnecting from cluster. 
    """
    try:
        #connect to MongoDB Atlas
        client = pymongo.MongoClient(MONGODB_ATLAS_URL, username=MONGODB_ATLAS_USER, password=MONGODB_ATLAS_PWD)
        logging.info("Successfully connected to MongoDB Atlas")
        #getting the database and collections
        db = client.bookstore
        authors_collection = db.authors
        books_collection = db.books
        #passing list of author IDs, printing number of authors in list
        author_ids = ['author_001', 'author_004']
        print(f"Authors: {authors_collection.count_documents({"id" : {"$in": author_ids}})}")
        #looping through athours in list and printing name
        for author_id in author_ids:
            author = authors_collection.find_one({"_id": author_id})
            print(f"{author.get('name')}")
            #getting books for author whose name was printed
            author_books = books_collection.find({"author_ids": author["_id"]})
            #looping through books to print title and year
            for book in author_books:
                title = book.get('title')
                year = book.get('published_year')
                print(f"  {title} ({year})")
    #except block
    except Exception as e:
        logging.info(f"Failed to connect to MongoDB Atlas, or another error occurred: {e}")
        raise e
    #closing connection
    finally:
        client.close()
        logging.info("Successfully disconnected from MongoDB Atlas")

if __name__ == "__main__":
    main()