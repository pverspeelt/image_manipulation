# Image Manipulation Tool

A Python utility for automatically applying random modifications to images. Perfect for generating diverse training datasets for computer vision models or testing image processing algorithms.

## Features

- **Multiple Modification Types**: Supports 10 different image transformations including cropping, blurring, noise addition, compression, rotation, color channel swapping, grayscale conversion, flipping, and text overlay.
- **Configurable Processing**: Control the number of modifications per image (fixed or random).
- **Comprehensive Logging**: Tracks all applied modifications with detailed parameters.
- **Format Support**: Handles JPG, JPEG, PNG, BMP, TIFF, and WEBP images.
- **Memory Efficient**: Processes images sequentially to minimize memory usage.

## Installation

1. Clone or download this repository
2. Navigate to the project directory
3. Create a virtual environment:
   ```bash
   python -m venv .venv
   ```
4. Activate the virtual environment:
   - Windows: `.venv\Scripts\activate`
   - Linux/Mac: `source .venv/bin/activate`
5. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Place your original images in the `data/original_images/` folder
2. Run the script:
   ```bash
   python image_manipulation.py
   ```
3. Find modified images in `data/modified_images/` and view logs in `data/logs/modifications.log`

### Configuration

Edit the constants at the top of `image_manipulation.py`:

- `INPUT_FOLDER`: Directory containing original images (default: "./data/original_images")
- `OUTPUT_FOLDER`: Directory for modified images (default: "./data/modified_images")
- `LOG_FILE`: Path to the log file (default: ".data/logs/modifications.log")
- `NUM_MODIFICATIONS`: Number of modifications per image
  - Positive integer: Apply exactly that many modifications
  - 0 or negative: Apply 1-3 random modifications

## Examples

### Apply 2 modifications per image
```python
NUM_MODIFICATIONS = 2
```

### Random modifications (1-3 per image)
```python
NUM_MODIFICATIONS = 0
```

### Sample Output
```
Processing images from './original_images'...
Applying up to 2 modifications per image

Created: example_mod_0000.jpg ← [2 mods] channel_swap RGB → RBG | JPEG_compression quality=83

Done! Modified images saved to './modified_images'
Log written to 'modifications.log'
Total images processed: 1
```

## Requirements

- Python 3.7+
- Dependencies listed in `requirements.txt`
  - numpy==2.4.4
  - pillow==12.2.0

## Supported Modifications

1. **Random Crop**: Crops 80-100% of original size at random positions
2. **Gaussian Blur**: Applies blur with radius 0.5-2.5
3. **Brightness/Contrast**: Adjusts by factors 0.7-1.3
4. **Add Noise**: Gaussian noise with std dev 5-25
5. **JPEG Compression**: Quality 30-90
6. **Slight Rotation**: -15° to +15° rotation
7. **Channel Swap**: Rearranges RGB channels
8. **Grayscale**: Converts to grayscale and back
9. **Horizontal Flip**: Mirrors the image
10. **Text Overlay**: Adds semi-transparent watermark text

## License

This project is open source. Please check for any license terms if distributing.

## Contributing

Feel free to submit issues or pull requests for improvements!