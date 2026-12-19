db = db.getSiblingDB("bookstore");

db.authors.drop()
doc = JSON.parse(fs.readFileSync("authors.json", "utf8"))
db.authors.insertMany(doc)

db.books.drop()
doc = JSON.parse(fs.readFileSync("books.json", "utf8"))
db.books.insertMany(doc)

db.authors.find()
db.books.find()

db.books.insertMany([
    {
        title: "Persuasion", 
        published_year: 1817, 
        author_ids: [ 'author_001' ]
    },
    {
        title: "Weapons of Math Destruction", 
        published_year: 2016, 
        author_ids: [ 'author_004' ]
    }
])

db.authors.insertOne({
    _id: 'author_004', 
    name: "Cathy O'Neil", 
    nationality: 'American', 
    bio: {
        short: 'American data scientist, mathematician, and author.', 
        long: "Catherine Helen O'Neil (born 1972) is an American mathematician, data scientist, and author. She is the author of the New York Times best-seller Weapons of Math Destruction, and opinion columns in Bloomberg View. O'Neil was active in the Occupy movement."
    }
}) 

db.books.find({ author_ids: { $in: ["author_001", "author_004"] } })