# Lab 10: Knowledge check

**Take the screenshot for question 1, and answer question 2 below it, in your own words, in one to three sentences.** Replace the `...` below **Your answer:** with your text.

## 1. From the URL to the function

A classmate calls `${API}books/pg74.txt` and gets an error. To help, you need to know which Lambda function answered the request. In the **AWS Console**, open **API Gateway** → **APIs** → `book-analyzer` → **Resources**, click the `GET` method under `/books/{key}`, and look at its **Integration request**: the setting that tells API Gateway where to pass the request.

Take a screenshot that shows the integration request and the Lambda function it names, and save it as `results/api-gateway.png`.

## 2. Which Lambda function answers the request?

Name the Lambda function from your screenshot. Why did Chalice create this function instead of using `book-analyzer-dev-analyze_new_book` from Lab 07?

**Your answer:** Chalice uses book-analyzer-dev instead of Lab 07's `book-analyzer-dev-analyze_new_book because` the function from Lab 07 is triggered by an upload to the S3 bucket, and calls only `analyze_new_book` to generate the analysis for the book. However, `book-analyzer-dev` is triggered by a request passed from the API Gateway, and it calls the functions specified in the app.py that correspond to the route (e.g. get_book() for /books/{key}), which is a function `book-analyzer-dev-analyze_new_book` doesn't perform.
