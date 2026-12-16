"""Run with python3 taxonomy/bm25_check.py /path/to/hp.obo (2026-09-01)."""
import csv
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


def tokens(text):
    return re.findall('[a-z0-9]+', text.lower())


def active_terms(path):
    for block in path.read_text().split('\n[Term]\n')[1:]:
        block = block.split('\n[', 1)[0]
        if '\nis_obsolete: true' in block:
            continue
        identifier = block.splitlines()[0].split()[1]
        fields = re.findall(r'^name: (.+)$', block, re.M)
        fields.extend(re.findall(r'^(?:synonym|def): "((?:[^"\\]|\\.)*)"', block, re.M))
        yield identifier, tokens(' '.join(fields))


def main(path):
    folder = Path(__file__).parent
    postings = defaultdict(list)
    lengths = {}
    for identifier, words in active_terms(path):
        lengths[identifier] = len(words)
        for word, frequency in Counter(words).items():
            postings[word].append((identifier, frequency))
    count = len(lengths)
    assert count == 19894
    average = sum(lengths.values()) / count
    with (folder / 'hpo_alignment.csv').open(encoding='utf-8-sig') as source:
        rows = list(csv.DictReader(source))
    with (folder / 'bm25_ranks.csv').open('w', newline='') as target:
        writer = csv.writer(target, lineterminator='\n')
        writer.writerow(['local', 'selected_HPO', 'rank', 'top_candidate'])
        for row in rows:
            scores = Counter()
            for word in sorted(set(tokens(row['name'] + ' ' + row['local_definition']))):
                hits = postings[word]
                weight = math.log(1 + (count - len(hits) + 0.5) / (len(hits) + 0.5))
                for identifier, frequency in hits:
                    norm = 1.2 * (0.25 + 0.75 * lengths[identifier] / average)
                    scores[identifier] += weight * frequency * 2.2 / (frequency + norm)
            order = sorted(scores, key=lambda term: (-scores[term], term))
            selected = row['HPO']
            rank = order.index(selected) + 1 if selected in scores else ''
            writer.writerow([row['local'], selected, rank, order[0] if order else ''])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
