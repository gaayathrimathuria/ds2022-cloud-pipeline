# Lab 09: Knowledge check

**Answer each question below it, in your own words, in one to three sentences.** Replace the `...` below **Your answer:** with your text.

## 1. Credentials in the image?

Assume you want to share your image with others and make it publicly available on `ghcr.io`, so that anyone can pull it and run the analysis. A teammate suggests adding `COPY .aws /home/app/.aws` to the `Dockerfile`, so that nobody has to type `-v ~/.aws:/home/app/.aws:ro` any more. (This is a thought experiment: keep your own package private.)

**Your answer:** 

One reason this is a bad idea is because every file copied because an image layer, meaning that anyone who pulled it could read my credentials and then be able to use and change data and resources in my AWS account. The second reason is that session keys in Learner Lab are temporary, so the image would stop working when the session ends.


## 2. Where did the Atlas password come from?

In Step 4, you ran the analysis once with `-v ~/.aws:/home/app/.aws:ro` only, without the three `-e` options. The container still wrote to your Atlas cluster.

*Hint:* Read `get_atlas_settings()` in `src/book_analysis/analyze.py`.

**Your answer:** 
In get_atlas_settings(), the function first checks if MONGODB_ATLAS_URL is set. Since we didn't set it using -e in this run, the function falls back to SSM parameter store, calling setting up a boto3 client and calling get_parameter() ("boto3.client("ssm", region_name=REGION).get_parameter(Name=SSM_PARAMETER, WithDecryption=True)"). Boto3 finds the mounted aws credentials before SSM returns the stored, decrypted value that's turned into a dictionary with url, user and password then used to connect to Atlas (json.loads(resp["Parameter"]["Value"])) and the connect() function.


## 3. Same tag, different image

Run `docker images book-analysis`, and note the image ID of `book-analysis:0.1.0`. Then change the `description` in the `LABEL` of your `Dockerfile`, build again with the same command, `docker build -t book-analysis:0.1.0 .`, and run `docker images book-analysis` again.

**Your answer:** 
Before: e1dfceeb5aca, after: 37a0158d5255. If a user reruns the analysis and/or compares results they wouldn't be able to tell what/why something changed or figure out which image produced which output. Additionally, someone who already pulled it would be running a different image than someone who pulled it after. Instead, if I wanted to make a change, I'd change the version number so that one image is tied to one name.
