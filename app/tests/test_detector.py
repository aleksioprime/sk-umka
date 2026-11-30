"""Проверки фильтрации результатов YOLO без загрузки весов."""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from sorter.config import AppConfig
from sorter.detector import YoloDetector


def box(class_id, width, confidence):
    coordinates = Mock()
    coordinates.cpu().tolist.return_value = [0, 0, width, width]
    return SimpleNamespace(cls=[class_id], xyxy=[coordinates], conf=[confidence])


class YoloDetectorTests(unittest.TestCase):
    def detect(self, boxes):
        detector = YoloDetector.__new__(YoloDetector)
        detector.config = AppConfig()
        result = SimpleNamespace(names={0: "hand", 1: "papper", 2: "empty"}, boxes=boxes)
        detector.model = Mock()
        detector.model.predict.return_value = [result]
        return detector.detect(object())

    def test_small_hand_is_reported_even_with_more_confident_object(self):
        detections = self.detect([box(1, 80, 0.95), box(0, 20, 0.7)])
        self.assertTrue(detections.hand_present)
        self.assertEqual(detections.object_detection.class_name, "paper")
        self.assertEqual(detections.object_detection.class_id, 1)

    def test_hand_alone_is_not_a_sortable_object(self):
        detections = self.detect([box(0, 80, 0.9), box(2, 80, 0.9)])
        self.assertTrue(detections.hand_present)
        self.assertIsNone(detections.object_detection)

    def test_without_hand_the_existing_object_filters_apply(self):
        detections = self.detect([box(2, 80, 0.99), box(1, 20, 0.98)])
        self.assertFalse(detections.hand_present)
        self.assertIsNone(detections.object_detection)
