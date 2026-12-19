"""Busca prioriza obras conhecidas (corrigir-testes-colaborador-deploy)."""
import unittest

from Codeboxd_main.services import catalog


def item(title, popularity=0, original='', kind='movie'):
    return catalog.media('tmdb', kind, title, title, search_titles=[original], popularity=popularity)


class SearchPopularityTests(unittest.TestCase):
    def test_famous_partial_match_beats_obscure_exact_titles(self):
        avengers = item('Vingadores: Doutor Destino', 1623.6 + 4.7, 'Avengers: Doomsday')
        obscure_1928 = item('Doomsday', 0.4 + 0.04)
        obscure_tv = item('Doomsday', 0.2, kind='series')
        ranked = catalog.relevant_results('Doomsday', [obscure_1928, obscure_tv, avengers])
        self.assertEqual(ranked[0], avengers)
        self.assertEqual(len(ranked), 3)  # menos populares continuam encontráveis

    def test_exact_title_still_wins_between_similar_popularity(self):
        exact, partial = item('Duna', 50), item('Duna: Parte Dois', 50)
        self.assertEqual(catalog.relevant_results('Duna', [partial, exact]), [exact, partial])

    def test_popularity_never_brings_unmatched_titles(self):
        self.assertEqual(catalog.relevant_results('Doomsday', [item('Vingadores: Ultimato', 9999)]), [])

    def test_provider_popularity_is_read_safely(self):
        tmdb = catalog.tmdb_item({'id': 1, 'title': 'X', 'popularity': 10, 'vote_count': 500}, 'movie')
        self.assertEqual(tmdb['popularity'], 15.0)
        for bad in (None, 'abc', float('nan'), float('inf'), -5):
            self.assertEqual(catalog._popularity(bad), 0.0)
        book = catalog.book_item({'key': '/works/OL1W', 'title': 'Livro', 'edition_count': 7})
        self.assertEqual(book['popularity'], 14.0)
        anime = catalog.kitsu_item({'id': '1', 'attributes': {'canonicalTitle': 'A', 'userCount': 25000}})
        self.assertEqual(anime['popularity'], 250.0)


if __name__ == '__main__':
    unittest.main()
