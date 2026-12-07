# main_optimized.py

from optimized_data_analyzer import OptimizedDataAnalyzer

OUTPUT_FILE = "analysis_results.json"


def main() -> None:
    """Run a demonstration of the OptimizedDataAnalyzer capabilities."""
    print("=" * 60)
    print("DataAnalyzer — demo")
    print("=" * 60)

    # 1. Create analyzer and generate random data.
    analyzer = OptimizedDataAnalyzer(data_size=1000)
    print(f"\n[1] Generated random data: {len(analyzer.data)} elements "
          f"(min={analyzer.data.min():.2f}, max={analyzer.data.max():.2f})")

    # 2. Compute statistics.
    statistics = analyzer.calculate_statistics()
    print("\n[2] Statistics:")
    for key, value in statistics.to_dict().items():
        print(f"    {key:>18}: {value:.4f}")

    # 3. Search correlations.
    correlations = analyzer.find_correlations(sample_size=10)
    print(f"\n[3] Found {len(correlations)} correlation pairs; top 5:")
    for item in correlations[:5]:
        print(f"    correlation={item['correlation']:+.4f} "
              f"(sample_size={item['sample_size']:.0f})")

    # 4. Save results to JSON.
    analyzer.save_results(OUTPUT_FILE)
    print(f"\n[4] Results saved to: {OUTPUT_FILE}")

    print("\nDone.")


if __name__ == "__main__":
    main()
