import requests
import os
import hashlib
from urllib.parse import urlparse
from pathlib import Path

def create_image_fetcher():
    """
    Ubuntu Image Fetcher - A tool for mindfully collecting images from the web
    Inspired by the Ubuntu philosophy: "I am because we are"
    """
    
    # Create directory for fetched images
    IMAGE_DIR = "Fetched_Images"
    os.makedirs(IMAGE_DIR, exist_ok=True)
    
    # Track downloaded images to prevent duplicates
    downloaded_hashes = set()
    
    def calculate_file_hash(content):
        """Calculate MD5 hash of file content to detect duplicates"""
        return hashlib.md5(content).hexdigest()
    
    def is_safe_file_type(filename):
        """Check if the file type is safe for download"""
        safe_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff'}
        file_ext = os.path.splitext(filename)[1].lower()
        return file_ext in safe_extensions
    
    def get_filename_from_url(url, response):
        """
        Extract filename from URL or generate appropriate filename
        Respects Content-Disposition header if present
        """
        # Check Content-Disposition header first
        content_disposition = response.headers.get('Content-Disposition', '')
        if 'filename=' in content_disposition:
            filename = content_disposition.split('filename=')[1].strip('"\'')
            return filename
        
        # Extract from URL path
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        
        # If no filename in URL, generate one based on content type
        if not filename or '.' not in filename:
            content_type = response.headers.get('Content-Type', '').split('/')[-1]
            if content_type in ['jpeg', 'png', 'gif', 'bmp', 'webp']:
                filename = f"ubuntu_image.{content_type}"
            else:
                filename = "ubuntu_image.jpg"
        
        return filename
    
    def validate_response(response):
        """Validate HTTP response before processing"""
        # Check status code
        if response.status_code != 200:
            raise requests.exceptions.HTTPError(f"HTTP {response.status_code}")
        
        # Check content type
        content_type = response.headers.get('Content-Type', '').lower()
        if not content_type.startswith('image/'):
            raise ValueError(f"URL does not point to an image (Content-Type: {content_type})")
        
        # Check content length (max 10MB for safety)
        content_length = response.headers.get('Content-Length')
        if content_length and int(content_length) > 10 * 1024 * 1024:
            raise ValueError("File size exceeds 10MB limit")
        
        return True
    
    def download_image(url):
        """
        Download an image from the given URL with Ubuntu principles:
        - Community: Connect to the wider web
        - Respect: Handle errors gracefully
        - Sharing: Organize content for later appreciation
        - Practicality: Serve real needs safely
        """
        try:
            print(f"🔄 Connecting to {urlparse(url).netloc}...")
            
            # Set respectful headers to identify our application
            headers = {
                'User-Agent': 'UbuntuImageFetcher/1.0 (Community Project)',
                'Accept': 'image/*',
                'Accept-Language': 'en-US,en;q=0.5',
            }
            
            # Make request with timeout and size limits
            response = requests.get(
                url, 
                headers=headers, 
                timeout=15,
                stream=True  # Stream for large files
            )
            
            # Validate response
            validate_response(response)
            
            # Read content with size limit
            content = b''
            for chunk in response.iter_content(chunk_size=8192):
                content += chunk
                if len(content) > 10 * 1024 * 1024:  # 10MB limit
                    response.close()
                    raise ValueError("Image exceeds size limit")
            
            # Check for duplicates
            content_hash = calculate_file_hash(content)
            if content_hash in downloaded_hashes:
                print("✓ Image already exists in collection (duplicate not downloaded)")
                return None, content_hash
            
            # Get appropriate filename
            filename = get_filename_from_url(url, response)
            
            # Validate file type
            if not is_safe_file_type(filename):
                raise ValueError(f"Unsafe file type: {os.path.splitext(filename)[1]}")
            
            # Save file
            filepath = os.path.join(IMAGE_DIR, filename)
            
            # Handle filename conflicts
            counter = 1
            base_name, extension = os.path.splitext(filename)
            while os.path.exists(filepath):
                filename = f"{base_name}_{counter}{extension}"
                filepath = os.path.join(IMAGE_DIR, filename)
                counter += 1
            
            with open(filepath, 'wb') as f:
                f.write(content)
            
            # Add to downloaded set
            downloaded_hashes.add(content_hash)
            
            return filepath, content_hash
            
        except requests.exceptions.RequestException as e:
            print(f"✗ Connection error: {e}")
            return None, None
        except ValueError as e:
            print(f"✗ Validation error: {e}")
            return None, None
        except Exception as e:
            print(f"✗ Unexpected error: {e}")
            return None, None
    
    def fetch_multiple_images(urls):
        """Fetch multiple images with Ubuntu spirit"""
        successful_downloads = 0
        
        for i, url in enumerate(urls, 1):
            print(f"\n🌐 Processing image {i} of {len(urls)}")
            url = url.strip()
            
            if not url:
                print("Skipping empty URL")
                continue
            
            filepath, content_hash = download_image(url)
            
            if filepath:
                print(f"✓ Successfully fetched: {os.path.basename(filepath)}")
                print(f"✓ Saved to: {filepath}")
                successful_downloads += 1
            else:
                if content_hash:  # Duplicate
                    successful_downloads += 1  # Count as "success" for collection
                print("✗ Could not download image")
        
        return successful_downloads
    
    return fetch_multiple_images

def main():
    """Main function embodying the Ubuntu philosophy"""
    print("=" * 60)
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web")
    print("Inspired by: 'I am because we are'")
    print("=" * 60)
    
    fetcher = create_image_fetcher()
    
    while True:
        print("\nHow would you like to proceed?")
        print("1. Enter a single image URL")
        print("2. Enter multiple URLs (separated by commas or new lines)")
        print("3. Exit")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == '1':
            url = input("\nPlease enter the image URL: ").strip()
            if url:
                print()
                successful = fetcher([url])
                if successful:
                    print("\n🌈 Connection strengthened. Community enriched.")
                else:
                    print("\n💫 The attempt was made. Sometimes connections fail, but the community remains.")
        
        elif choice == '2':
            print("\nEnter multiple URLs (press Enter twice when finished):")
            urls = []
            while True:
                try:
                    line = input()
                    if not line:
                        break
                    # Split by commas and strip whitespace
                    new_urls = [u.strip() for u in line.split(',') if u.strip()]
                    urls.extend(new_urls)
                except EOFError:
                    break
            
            if urls:
                print(f"\n🔄 Preparing to fetch {len(urls)} images...")
                successful = fetcher(urls)
                print(f"\n✅ Successfully processed {successful} of {len(urls)} images")
                print("🌍 Each connection strengthens our digital community")
        
        elif choice == '3':
            print("\n🙏 Thank you for participating in our community")
            print("Remember: 'A person is a person through other persons.'")
            break
        
        else:
            print("Please enter a valid choice (1-3)")

if __name__ == "__main__":
    main()