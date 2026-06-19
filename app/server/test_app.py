import unittest
from unittest.mock import patch, MagicMock
import json
from collections import namedtuple
from app import app  # Changed from relative import to absolute import

# filepath: app/server/test_app.py
class TestApp(unittest.TestCase):
    def setUp(self):
        # Create a test client using Flask's test client
        self.app = app.test_client()
        self.app.testing = True
        # Turn off database initialization for tests
        app.config['TESTING'] = True
        
    def _create_mock_dog(self, dog_id, name, breed):
        """Helper method to create a mock dog with standard attributes"""
        dog = MagicMock(spec=['to_dict', 'id', 'name', 'breed'])
        dog.id = dog_id
        dog.name = name
        dog.breed = breed
        dog.to_dict.return_value = {'id': dog_id, 'name': name, 'breed': breed}
        return dog
        
    def _setup_query_mock(self, mock_query, dogs):
        """Helper method to configure the query mock"""
        mock_query_instance = MagicMock()
        mock_query.return_value = mock_query_instance
        mock_query_instance.join.return_value = mock_query_instance
        mock_query_instance.count.return_value = len(dogs)
        mock_query_instance.offset.return_value = mock_query_instance
        mock_query_instance.limit.return_value = mock_query_instance
        mock_query_instance.all.return_value = dogs
        return mock_query_instance

    def _create_breed_row(self, breed_id, name, dog_count):
        """Helper for aggregate breed rows compatible with tuple and attribute access"""
        breed_row = namedtuple('BreedRow', ['id', 'name', 'dog_count'])
        return breed_row(breed_id, name, dog_count)

    @patch('app.db.session.query')
    def test_get_dogs_success(self, mock_query):
        """Test successful retrieval of multiple dogs"""
        # Arrange
        dog1 = self._create_mock_dog(1, "Buddy", "Labrador")
        dog2 = self._create_mock_dog(2, "Max", "German Shepherd")
        mock_dogs = [dog1, dog2]
        
        self._setup_query_mock(mock_query, mock_dogs)
        
        # Act
        response = self.app.get('/api/dogs')
        
        # Assert
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(len(data['dogs']), 2)
        self.assertEqual(data['page'], 1)
        self.assertEqual(data['total'], 2)
        
        # Verify first dog
        self.assertEqual(data['dogs'][0]['id'], 1)
        self.assertEqual(data['dogs'][0]['name'], "Buddy")
        self.assertEqual(data['dogs'][0]['breed'], "Labrador")
        
        # Verify second dog
        self.assertEqual(data['dogs'][1]['id'], 2)
        self.assertEqual(data['dogs'][1]['name'], "Max")
        self.assertEqual(data['dogs'][1]['breed'], "German Shepherd")
        
        # Verify query was called
        mock_query.assert_called_once()
        
    @patch('app.db.session.query')
    def test_get_dogs_empty(self, mock_query):
        """Test retrieval when no dogs are available"""
        # Arrange
        self._setup_query_mock(mock_query, [])
        
        # Act
        response = self.app.get('/api/dogs')
        
        # Assert
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['dogs'], [])
        self.assertEqual(data['total'], 0)
        
    @patch('app.db.session.query')
    def test_get_dogs_structure(self, mock_query):
        """Test the response structure for a single dog"""
        # Arrange
        dog = self._create_mock_dog(1, "Buddy", "Labrador")
        self._setup_query_mock(mock_query, [dog])
        
        # Act
        response = self.app.get('/api/dogs')
        
        # Assert
        data = json.loads(response.data)
        self.assertIn('dogs', data)
        self.assertIn('page', data)
        self.assertIn('total', data)
        self.assertIn('total_pages', data)
        self.assertTrue(isinstance(data['dogs'], list))
        self.assertEqual(len(data['dogs']), 1)
        self.assertEqual(set(data['dogs'][0].keys()), {'id', 'name', 'breed'})

    @patch('app.db.session.query')
    def test_get_breeds_returns_counts(self, mock_query):
        """BR-01: breeds with dogs return correct counts"""
        # Arrange
        rows = [
            self._create_breed_row(1, "Beagle", 3),
            self._create_breed_row(2, "Labrador Retriever", 2)
        ]
        mock_query_instance = MagicMock()
        mock_query.return_value = mock_query_instance
        mock_query_instance.outerjoin.return_value = mock_query_instance
        mock_query_instance.group_by.return_value = mock_query_instance
        mock_query_instance.order_by.return_value = mock_query_instance
        mock_query_instance.all.return_value = rows

        # Act
        response = self.app.get('/api/breeds')

        # Assert
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        counts_by_name = {breed['name']: breed['dog_count'] for breed in data['breeds']}
        self.assertEqual(counts_by_name["Beagle"], 3)
        self.assertEqual(counts_by_name["Labrador Retriever"], 2)

    @patch('app.db.session.query')
    def test_get_breeds_includes_breeds_with_zero_dogs(self, mock_query):
        """BR-02: breeds without dogs are included with dog_count=0"""
        # Arrange
        rows = [
            self._create_breed_row(1, "Beagle", 1),
            self._create_breed_row(2, "Pug", 0)
        ]
        mock_query_instance = MagicMock()
        mock_query.return_value = mock_query_instance
        mock_query_instance.outerjoin.return_value = mock_query_instance
        mock_query_instance.group_by.return_value = mock_query_instance
        mock_query_instance.order_by.return_value = mock_query_instance
        mock_query_instance.all.return_value = rows

        # Act
        response = self.app.get('/api/breeds')

        # Assert
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        counts_by_name = {breed['name']: breed['dog_count'] for breed in data['breeds']}
        self.assertIn("Pug", counts_by_name)
        self.assertEqual(counts_by_name["Pug"], 0)

    @patch('app.db.session.query')
    def test_get_breeds_sorted_alphabetically(self, mock_query):
        """BR-03: breeds are returned in alphabetical order"""
        # Arrange
        rows = [
            self._create_breed_row(2, "akita", 1),
            self._create_breed_row(1, "Beagle", 2),
            self._create_breed_row(3, "collie", 0)
        ]
        mock_query_instance = MagicMock()
        mock_query.return_value = mock_query_instance
        mock_query_instance.outerjoin.return_value = mock_query_instance
        mock_query_instance.group_by.return_value = mock_query_instance
        mock_query_instance.order_by.return_value = mock_query_instance
        mock_query_instance.all.return_value = rows

        # Act
        response = self.app.get('/api/breeds')

        # Assert
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual([breed['name'] for breed in data['breeds']], ["akita", "Beagle", "collie"])
        mock_query_instance.order_by.assert_called_once()

    @patch('app.db.session.query')
    def test_get_breeds_empty(self, mock_query):
        """BR-04: empty result when there are no breeds"""
        # Arrange
        mock_query_instance = MagicMock()
        mock_query.return_value = mock_query_instance
        mock_query_instance.outerjoin.return_value = mock_query_instance
        mock_query_instance.group_by.return_value = mock_query_instance
        mock_query_instance.order_by.return_value = mock_query_instance
        mock_query_instance.all.return_value = []

        # Act
        response = self.app.get('/api/breeds')

        # Assert
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['breeds'], [])
        self.assertEqual(data['total'], 0)

    # ------------------------------------------------------------------ #
    # FEAT-0002: Filtrar perros por raza — FD-01..FD-05                   #
    # ------------------------------------------------------------------ #

    @patch('app.db.session.query')
    def test_filter_dogs_by_breed_returns_only_that_breed(self, mock_query):
        """FD-01: GET /api/dogs?breed_id=1 returns only dogs of that breed"""
        dog1 = self._create_mock_dog(1, "Buddy", "Golden Retriever")
        dog2 = self._create_mock_dog(2, "Bella", "Golden Retriever")
        dog3 = self._create_mock_dog(3, "Rocky", "Golden Retriever")
        mock_query_instance = self._setup_query_mock(mock_query, [dog1, dog2, dog3])
        mock_query_instance.filter.return_value = mock_query_instance

        response = self.app.get('/api/dogs?breed_id=1')

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['dogs']), 3)
        for dog in data['dogs']:
            self.assertEqual(dog['breed'], 'Golden Retriever')
        mock_query_instance.filter.assert_called_once()

    @patch('app.db.session.query')
    def test_filter_dogs_by_breed_no_results_returns_empty(self, mock_query):
        """FD-02: GET /api/dogs?breed_id=2 returns 200 with empty list when no dogs"""
        mock_query_instance = self._setup_query_mock(mock_query, [])
        mock_query_instance.filter.return_value = mock_query_instance

        response = self.app.get('/api/dogs?breed_id=2')

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['dogs'], [])
        self.assertEqual(data['total'], 0)

    def test_filter_dogs_by_invalid_breed_id_returns_400(self):
        """FD-03: GET /api/dogs?breed_id=abc returns 400 with error field"""
        response = self.app.get('/api/dogs?breed_id=abc')

        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('error', data)
        self.assertEqual(data['error'], 'breed_id must be a valid integer')

    @patch('app.db.session.query')
    def test_get_dogs_without_breed_filter_unchanged(self, mock_query):
        """FD-04: GET /api/dogs (no breed_id) preserves existing behaviour"""
        dog1 = self._create_mock_dog(1, "Buddy", "Labrador")
        dog2 = self._create_mock_dog(2, "Max", "German Shepherd")
        dog3 = self._create_mock_dog(3, "Rex", "Poodle")
        mock_query_instance = self._setup_query_mock(mock_query, [dog1, dog2, dog3])

        response = self.app.get('/api/dogs')

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['dogs']), 3)
        self.assertEqual(data['total'], 3)
        self.assertIn('page', data)
        self.assertIn('per_page', data)
        self.assertIn('total_pages', data)
        mock_query_instance.filter.assert_not_called()

    @patch('app.db.session.query')
    def test_filter_dogs_by_breed_with_pagination(self, mock_query):
        """FD-05: GET /api/dogs?breed_id=1&page=2&per_page=6 paginates filtered results"""
        dog1 = self._create_mock_dog(7, "Snow", "Husky")
        dog2 = self._create_mock_dog(8, "Wolf", "Husky")
        mock_query_instance = self._setup_query_mock(mock_query, [dog1, dog2])
        mock_query_instance.filter.return_value = mock_query_instance
        mock_query_instance.count.return_value = 8

        response = self.app.get('/api/dogs?breed_id=1&page=2&per_page=6')

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['dogs']), 2)
        self.assertEqual(data['page'], 2)
        self.assertEqual(data['total'], 8)
        self.assertEqual(data['total_pages'], 2)

    @patch('app.db.session.query')
    def test_get_breeds_total_matches_length(self, mock_query):
        """BR-05: total matches the length of breeds list"""
        # Arrange
        rows = [
            self._create_breed_row(1, "Beagle", 1),
            self._create_breed_row(2, "Collie", 0),
            self._create_breed_row(3, "Dalmatian", 4)
        ]
        mock_query_instance = MagicMock()
        mock_query.return_value = mock_query_instance
        mock_query_instance.outerjoin.return_value = mock_query_instance
        mock_query_instance.group_by.return_value = mock_query_instance
        mock_query_instance.order_by.return_value = mock_query_instance
        mock_query_instance.all.return_value = rows

        # Act
        response = self.app.get('/api/breeds')

        # Assert
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['total'], len(data['breeds']))

    @patch('app.db.session.query')
    def test_get_breeds_cache_headers(self, mock_query):
        """BR-06: cache header is set to public, max-age=60"""
        # Arrange
        rows = [
            self._create_breed_row(1, "Beagle", 1)
        ]
        mock_query_instance = MagicMock()
        mock_query.return_value = mock_query_instance
        mock_query_instance.outerjoin.return_value = mock_query_instance
        mock_query_instance.group_by.return_value = mock_query_instance
        mock_query_instance.order_by.return_value = mock_query_instance
        mock_query_instance.all.return_value = rows

        # Act
        response = self.app.get('/api/breeds')

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get('Cache-Control'), 'public, max-age=60')

    # ------------------------------------------------------------------ #
    # FEAT-0003: Buscar perros por nombre — SN-01..SN-08                  #
    # ------------------------------------------------------------------ #

    @patch('app.db.session.query')
    def test_search_by_name_substring_returns_matches(self, mock_query):
        """SN-01: GET /api/dogs?q=bud returns dogs with "bud" in name (case-insensitive)"""
        dog1 = self._create_mock_dog(1, "Buddy", "Golden Retriever")
        dog4 = self._create_mock_dog(4, "Budweiser", "Labrador")
        mock_query_instance = self._setup_query_mock(mock_query, [dog1, dog4])
        mock_query_instance.filter.return_value = mock_query_instance

        response = self.app.get('/api/dogs?q=bud')

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['dogs']), 2)
        self.assertEqual(data['total'], 2)
        dog_names = [dog['name'] for dog in data['dogs']]
        self.assertIn('Buddy', dog_names)
        self.assertIn('Budweiser', dog_names)
        mock_query_instance.filter.assert_called_once()

    @patch('app.db.session.query')
    def test_search_by_name_case_insensitive(self, mock_query):
        """SN-02: GET /api/dogs?q=BUDDY returns matches regardless of case"""
        dog1 = self._create_mock_dog(1, "Buddy", "Golden Retriever")
        mock_query_instance = self._setup_query_mock(mock_query, [dog1])
        mock_query_instance.filter.return_value = mock_query_instance

        response = self.app.get('/api/dogs?q=BUDDY')

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['dogs']), 1)
        self.assertEqual(data['dogs'][0]['name'], 'Buddy')
        self.assertEqual(data['total'], 1)

    @patch('app.db.session.query')
    def test_search_with_empty_q_returns_all_dogs(self, mock_query):
        """SN-03: GET /api/dogs?q= (empty) or no q returns all dogs without name filter"""
        dog1 = self._create_mock_dog(1, "Buddy", "Golden Retriever")
        dog2 = self._create_mock_dog(2, "Max", "German Shepherd")
        dog3 = self._create_mock_dog(3, "Bella", "Poodle")
        dog4 = self._create_mock_dog(4, "Budweiser", "Labrador")
        mock_query_instance = self._setup_query_mock(mock_query, [dog1, dog2, dog3, dog4])

        response = self.app.get('/api/dogs?q=')

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['dogs']), 4)
        self.assertEqual(data['total'], 4)

    @patch('app.db.session.query')
    def test_search_with_breed_id_combines_filters(self, mock_query):
        """SN-04: GET /api/dogs?q=bud&breed_id=1 applies both filters (AND logic)"""
        dog1 = self._create_mock_dog(1, "Buddy", "Golden Retriever")
        mock_query_instance = self._setup_query_mock(mock_query, [dog1])
        mock_query_instance.filter.return_value = mock_query_instance

        response = self.app.get('/api/dogs?q=bud&breed_id=1')

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['dogs']), 1)
        self.assertEqual(data['dogs'][0]['name'], 'Buddy')
        self.assertEqual(data['total'], 1)
        # Filter should be called twice: once for breed_id, once for q
        self.assertEqual(mock_query_instance.filter.call_count, 2)

    @patch('app.db.session.query')
    def test_search_with_no_results_returns_empty_list(self, mock_query):
        """SN-05: GET /api/dogs?q=zzznomatch returns 200 with empty dogs array"""
        mock_query_instance = self._setup_query_mock(mock_query, [])
        mock_query_instance.filter.return_value = mock_query_instance

        response = self.app.get('/api/dogs?q=zzznomatch')

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['dogs'], [])
        self.assertEqual(data['total'], 0)
        self.assertEqual(data['total_pages'], 1)

    @patch('app.db.session.query')
    def test_search_without_q_parameter_unchanged(self, mock_query):
        """SN-03 (alt): GET /api/dogs (no q) preserves existing behaviour"""
        dog1 = self._create_mock_dog(1, "Buddy", "Golden Retriever")
        dog2 = self._create_mock_dog(2, "Max", "German Shepherd")
        mock_query_instance = self._setup_query_mock(mock_query, [dog1, dog2])

        response = self.app.get('/api/dogs')

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['dogs']), 2)
        self.assertEqual(data['total'], 2)

    @patch('app.db.session.query')
    def test_search_with_pagination(self, mock_query):
        """Table test: q with pagination returns correct page of filtered results"""
        dog1 = self._create_mock_dog(5, "Alpha", "Poodle")
        dog2 = self._create_mock_dog(6, "Anchor", "Poodle")
        mock_query_instance = self._setup_query_mock(mock_query, [dog1, dog2])
        mock_query_instance.filter.return_value = mock_query_instance
        mock_query_instance.count.return_value = 9  # Total results with 'a' in name

        response = self.app.get('/api/dogs?q=a&page=2&per_page=3')

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['dogs']), 2)
        self.assertEqual(data['page'], 2)
        self.assertEqual(data['per_page'], 3)
        self.assertEqual(data['total'], 9)
        self.assertEqual(data['total_pages'], 3)


if __name__ == '__main__':
    unittest.main()