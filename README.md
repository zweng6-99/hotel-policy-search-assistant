# Hotel Policy Search Assistant

Hotel guests can enter a question and retrieve up to three policy passages for a selected property. This prototype compares keyword overlap with TF-IDF cosine similarity. It runs offline and uses only the Python standard library.

[Watch the 2-minute software demo on Illinois Media Space](https://mediaspace.illinois.edu/media/t/1_p51e5umt)


## Start on macOS

Double-click Start.command in Finder. Python 3 is required. Keep the terminal window open while using the site.

## Local website

From the extracted project folder, run `python3 web.py` and open http://127.0.0.1:8000 in your browser. Select a hotel and retrieval method, enter a guest question, and click **Search policies**. Press Ctrl+C in the terminal to stop. If the port is occupied, use `python3 web.py --port 8001` and open the printed address. The web interface calls the same Python search engine as the CLI. All processing stays on your computer.

## Command-line usage

Use Python 3.9 or later. Run these commands from the project directory.

```bash
python3 search.py --hotel harbor "Can I arrive after midnight?"
python3 search.py --hotel garden --method keyword "What time is checkout?"
python3 evaluate.py
```

The first command returns the late check-in policy. Each result shows the passage, its ranking score, and a source URL when one is available. The included Harbor and Garden properties and all their policies are fictional. The CLI identifies those passages as demo policies.

## Implementation

- `data/policies.json` holds passages with a unique ID, a hotel identifier, a title, the policy text, and a nullable source URL.
- `search.py` builds an index from the titles and passages. It lowercases and tokenizes both the corpus and the query and removes a small set of common words.
- The keyword baseline ranks by the number of distinct query terms found in the passage and title. TF-IDF scales raw term counts by smoothed inverse document frequency and compares normalized vectors with cosine similarity.
- Both methods filter results to the selected hotel, omit zero-score results, and resolve ties by policy ID. The score is a ranking signal. Scores from different methods use different scales.
- `data/questions.json` specifies each question, its hotel, and the IDs of relevant passages. If you change the policy corpus, update these labels as well.

## Evaluation

`evaluate.py` reports the rank of the first relevant passage for each question, Hit@3 (the fraction of questions with any relevant result in the top three), and MRR@3 (the mean reciprocal rank with a zero for misses).

On the ten fictional benchmark questions, both methods scored 7/10 on Hit@3 and 0.700 on MRR@3. This small sample did not show an improvement from TF-IDF. For example, the question about bringing a puppy missed the relevant passage about dogs because the system does not map synonyms. Testing against real hotel documents and independently written questions would provide a better estimate of usefulness.

## Tutorial outline

1. Introduce the problem and identify the two hotels as fictional examples.
2. Run the midnight-arrival query and show the matching passage.
3. Run `python3 search.py --hotel garden "Is breakfast included?"` and point out that the search is scoped to Garden.
4. Run `python3 evaluate.py` and explain Hit@3, the tie between the methods, and the puppy query as a failure case.

For the course submission, publish the code and README in a public repository. Record the tutorial, upload it to Illinois Media Space, and add both links and the required report hashtag to the TextData proposal once the work is complete.
