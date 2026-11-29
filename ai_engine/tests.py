from unittest.mock import MagicMock, patch

import numpy as np

from django.test import SimpleTestCase

from ai_engine import predict
from ai_engine.predict import predict_category

class AICategoryPredictionTests(SimpleTestCase):


        def test_empty_description_raises_error(self):

            with self.assertRaises(ValueError):
                predict_category('')


        def test_whitespace_description_raises_error(self):

            with self.assertRaises(ValueError):
                predict_category('       ')



        @patch('ai_engine.predict.load_model')
        def test_prediction_returns_category_and_confidence(self, mock_load_model):



            mock_model = MagicMock()



            mock_model.predict_proba.return_value = np.array([
                [0.10, 0.80, 0.10]
            ])

            mock_model.classes_ = [
                'Hardware',
                'Software',
                'Network'
            ]

            mock_load_model.return_value = mock_model

            result = predict_category(
                'My laptop application is not opening'
            )

            self.assertEqual(result['category'], 'Software')
            self.assertEqual(result['confidence'], 80.0)


        @patch('ai_engine.predict.load_model')
        def test_prediction_confidence_is_percentage(self, mock_load_model):




            mock_model = MagicMock()

            mock_model.predict_proba.return_value = np.array([
                [0.25, 0.65, 0.10]
            ])

            mock_model.classes_ = [
                'Hardware',
                'Software',
                'Network'
            ]

            mock_load_model.return_value = mock_model

            result = predict_category('Software application is crashing')

            self.assertEqual(result['confidence'], 65.0)
            self.assertGreaterEqual(result['confidence'], 0)
            self.assertLessEqual(result['confidence'], 100)



        @patch('ai_engine.predict.joblib.load')
        def test_model_is_loaded_only_once(self, mock_joblib_load):
            original_model = predict.model

            try:
                predict.model = None

                mock_model = object()
                mock_joblib_load.return_value = mock_model

                first_load = predict.load_model()
                second_load = predict.load_model()

                self.assertIs(first_load, mock_model)
                self.assertIs(second_load, mock_model)

                mock_joblib_load.assert_called_once()

            finally:
                predict.model = original_model



        def test_none_description_raises_error(self):

            with self.assertRaises(ValueError):
               predict_category(None)



        @patch('ai_engine.predict.load_model')
        def test_prediction_returns_expected_keys(self, mock_load_model):




            mock_model = MagicMock()

            mock_model.predict_proba.return_value = np.array([
                [0.70, 0.20, 0.10]
            ])

            mock_model.classes_ = [
                'Hardware',
                'Software',
                'Network'
            ]

            mock_load_model.return_value = mock_model

            result = predict_category('Laptop hardware issue')

            self.assertEqual(
                set(result.keys()),
                {'category', 'confidence'}
            )



        @patch('ai_engine.predict.load_model')
        def test_highest_probability_category_is_selected(self, mock_load_model):




            mock_model = MagicMock()

            mock_model.predict_proba.return_value = np.array([
                [0.15, 0.25, 0.60]
            ])

            mock_model.classes_ = [
                'Hardware',
                'Software',
                'Network'
            ]

            mock_load_model.return_value = mock_model

            result = predict_category('Office network connection failure')

            self.assertEqual(result['category'], 'Network')
            self.assertEqual(result['confidence'], 60.0)


        @patch('ai_engine.predict.MODEL_PATH')
        def test_missing_model_file_raises_clear_error(self, mock_model_path):

            mock_model_path.exists.return_value = False

            original_model = predict.model

            try:
                predict.model = None

                with self.assertRaisesMessage(
                    FileNotFoundError,
                    'Run'
                ):
                    predict.load_model()

            finally:
                predict.model = original_model
