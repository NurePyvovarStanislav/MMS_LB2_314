"""Додаткова перевірка бібліотек із методички в окремому середовищі."""
import tensorflow as tf
import keras
print("TensorFlow", tf.__version__, "Keras", keras.__version__)
print(tf.reduce_sum(tf.ones((2, 2))).numpy())
