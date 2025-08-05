#!/usr/bin/env python3
"""
Visualization script to analyze embedding differences for debugging face recognition.
This script helps identify which parts of the embeddings are diverging most.
"""

import numpy as np
import matplotlib.pyplot as plt
import os

def visualize_embedding_differences(username, stored_embedding_path, current_embedding_path=None):
    """
    Visualize differences between stored and current embeddings.
    
    Args:
        username: Username for the test
        stored_embedding_path: Path to stored embedding file
        current_embedding_path: Path to current embedding file (optional)
    """
    print(f"Visualizing embedding differences for {username}")
    
    # Load stored embedding
    if not os.path.exists(stored_embedding_path):
        print(f"Stored embedding file {stored_embedding_path} not found.")
        return
    
    stored_embedding = np.load(stored_embedding_path)
    print(f"Loaded stored embedding with shape: {stored_embedding.shape}")
    
    # If we have a current embedding file, load it
    if current_embedding_path and os.path.exists(current_embedding_path):
        current_embedding = np.load(current_embedding_path)
        print(f"Loaded current embedding with shape: {current_embedding.shape}")
    else:
        # Generate a sample current embedding with some noise for demonstration
        print("Generating sample current embedding with noise for demonstration")
        # Add some noise to simulate a slightly different face capture
        noise = np.random.normal(0, 0.1, stored_embedding.shape)
        current_embedding = stored_embedding + noise * 0.5  # Scale down the noise
        print(f"Generated current embedding with shape: {current_embedding.shape}")
    
    # Calculate difference
    diff = np.abs(stored_embedding - current_embedding)
    
    # Create visualization
    plt.figure(figsize=(15, 10))
    
    # Plot 1: Embedding values comparison
    plt.subplot(2, 2, 1)
    x = range(len(stored_embedding))
    plt.plot(x, stored_embedding, label='Stored Embedding', alpha=0.7)
    plt.plot(x, current_embedding, label='Current Embedding', alpha=0.7)
    plt.xlabel('Embedding Dimension')
    plt.ylabel('Value')
    plt.title('Embedding Values Comparison')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Plot 2: Difference distribution
    plt.subplot(2, 2, 2)
    plt.plot(x, diff)
    plt.xlabel('Embedding Dimension')
    plt.ylabel('Absolute Difference')
    plt.title('Embedding Difference Distribution')
    plt.grid(True, alpha=0.3)
    
    # Plot 3: Histogram of differences
    plt.subplot(2, 2, 3)
    plt.hist(diff, bins=50, alpha=0.7, color='skyblue', edgecolor='black')
    plt.xlabel('Difference Value')
    plt.ylabel('Frequency')
    plt.title('Histogram of Embedding Differences')
    plt.grid(True, alpha=0.3)
    
    # Plot 4: Cumulative difference
    plt.subplot(2, 2, 4)
    cumulative_diff = np.cumsum(diff)
    plt.plot(x, cumulative_diff)
    plt.xlabel('Embedding Dimension')
    plt.ylabel('Cumulative Difference')
    plt.title('Cumulative Embedding Difference')
    plt.grid(True, alpha=0.3)
    
    # Add overall statistics as text
    avg_diff = np.mean(diff)
    max_diff = np.max(diff)
    min_diff = np.min(diff)
    std_diff = np.std(diff)
    
    stats_text = f"Statistics:\nMean Diff: {avg_diff:.4f}\nMax Diff: {max_diff:.4f}\nMin Diff: {min_diff:.4f}\nStd Dev: {std_diff:.4f}"
    plt.figtext(0.02, 0.02, stats_text, fontsize=10, bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgray"))
    
    plt.suptitle(f'Embedding Analysis for {username}', fontsize=16)
    plt.tight_layout()
    
    # Save the plot
    output_file = f"embedding_analysis_{username}.png"
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Visualization saved to {output_file}")
    
    # Show some key metrics
    print("\nKey Metrics:")
    print(f"  Average difference: {avg_diff:.4f}")
    print(f"  Maximum difference: {max_diff:.4f}")
    print(f"  Standard deviation: {std_diff:.4f}")
    print(f"  Distance (L2 norm): {np.linalg.norm(diff):.4f}")
    
    # Threshold analysis
    distances = [0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
    distance = np.linalg.norm(diff)
    
    print("\nThreshold Analysis:")
    for threshold in distances:
        status = "PASS" if distance < threshold else "FAIL"
        print(f"  Distance < {threshold}: {status}")
    
    return output_file

def analyze_debug_images(username):
    """
    Analyze debug images to understand face recognition issues.
    
    Args:
        username: Username for analysis
    """
    print(f"\nAnalyzing debug images for {username}")
    
    # Look for debug images
    debug_patterns = [
        f"debug_register_{username}_",
        f"debug_login_{username}_"
    ]
    
    debug_files = []
    for pattern in debug_patterns:
        for file in os.listdir("."):
            if file.startswith(pattern) and file.endswith(".jpg"):
                debug_files.append(file)
    
    if debug_files:
        print(f"Found {len(debug_files)} debug images:")
        for file in debug_files:
            print(f"  - {file}")
    else:
        print("No debug images found.")
    
    return debug_files

if __name__ == "__main__":
    print("Embedding Visualization Tool")
    print("=" * 30)
    
    # Example usage
    username = "hello"  # Example username
    stored_embedding_path = "encodings/hello.npy"  # Example path
    
    # Analyze debug images
    debug_files = analyze_debug_images(username)
    
    # Visualize embedding differences
    if os.path.exists(stored_embedding_path):
        output_file = visualize_embedding_differences(username, stored_embedding_path)
        print(f"\nVisualization complete. Check {output_file} for details.")
        print("\nTo improve face recognition accuracy:")
        print("1. Ensure consistent lighting between registration and login")
        print("2. Maintain similar head pose and positioning")
        print("3. Use multiple frames and average the embeddings")
        print("4. Adjust the distance threshold based on your observations")
    else:
        print(f"\nStored embedding not found at {stored_embedding_path}")
        print("Please run a face registration first to generate the embedding file.")
