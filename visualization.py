"""
Market Intelligence Data Exploration Examples
Use this script or convert to Jupyter notebook for interactive analysis
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import json

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")


def load_data(filepath='market_data.parquet'):
    """Load the collected data"""
    print("Loading data...")
    df = pd.read_parquet(filepath)

    # Parse list columns
    if isinstance(df['mentions'].iloc[0], str):
        df['mentions'] = df['mentions'].apply(json.loads)
        df['hashtags'] = df['hashtags'].apply(json.loads)

    print(f"✓ Loaded {len(df):,} tweets")
    return df


def basic_exploration(df):
    """Basic data exploration"""
    print("\n" + "=" * 60)
    print("BASIC EXPLORATION")
    print("=" * 60)

    print("\nDataset Shape:", df.shape)
    print("\nColumn Names:")
    print(df.columns.tolist())

    print("\nData Types:")
    print(df.dtypes)

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nBasic Statistics:")
    print(df[['likes', 'retweets', 'replies', 'engagement_score',
              'sentiment_score', 'trading_signal']].describe())


def temporal_analysis(df):
    """Analyze temporal patterns"""
    print("\n" + "=" * 60)
    print("TEMPORAL ANALYSIS")
    print("=" * 60)

    # Tweets by hour
    hourly_counts = df.groupby(df['timestamp'].dt.hour).size()
    print("\nTweets by Hour:")
    print(hourly_counts)

    # Peak hours
    peak_hour = hourly_counts.idxmax()
    print(f"\nPeak Activity Hour: {peak_hour}:00 ({hourly_counts[peak_hour]} tweets)")

    # Sentiment by hour
    hourly_sentiment = df.groupby(df['timestamp'].dt.hour)['sentiment_score'].mean()
    print("\nAverage Sentiment by Hour:")
    print(hourly_sentiment.round(3))

    # Plot
    fig, axes = plt.subplots(2, 1, figsize=(12, 8))

    axes[0].bar(hourly_counts.index, hourly_counts.values, color='steelblue', alpha=0.7)
    axes[0].set_xlabel('Hour of Day')
    axes[0].set_ylabel('Number of Tweets')
    axes[0].set_title('Tweet Volume by Hour', fontweight='bold')
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(hourly_sentiment.index, hourly_sentiment.values,
                 marker='o', linewidth=2, color='darkgreen')
    axes[1].axhline(y=0, color='red', linestyle='--', alpha=0.5)
    axes[1].set_xlabel('Hour of Day')
    axes[1].set_ylabel('Average Sentiment')
    axes[1].set_title('Sentiment Trend by Hour', fontweight='bold')
    axes[1].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('temporal_analysis.png', dpi=100)
    print("\n✓ Saved: temporal_analysis.png")
    plt.close()


def engagement_analysis(df):
    """Analyze engagement patterns"""
    print("\n" + "=" * 60)
    print("ENGAGEMENT ANALYSIS")
    print("=" * 60)

    # Top engaged tweets
    top_tweets = df.nlargest(10, 'engagement_score')[
        ['username', 'content', 'likes', 'retweets', 'engagement_score']
    ]
    print("\nTop 10 Most Engaged Tweets:")
    for idx, row in top_tweets.iterrows():
        print(f"\n@{row['username']} (Score: {row['engagement_score']:.0f})")
        print(f"  {row['content'][:100]}...")
        print(f"  ❤️ {row['likes']} | 🔁 {row['retweets']}")

    # Engagement distribution
    print("\nEngagement Quartiles:")
    print(df['engagement_score'].quantile([0.25, 0.5, 0.75, 0.95, 0.99]))

    # Correlation
    print("\nCorrelation with Sentiment:")
    print(f"Engagement vs Sentiment: {df['engagement_score'].corr(df['sentiment_score']):.3f}")

    # Visualization
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Log-scale histogram
    axes[0].hist(np.log1p(df['engagement_score']), bins=50,
                 color='coral', alpha=0.7, edgecolor='black')
    axes[0].set_xlabel('Log(Engagement Score + 1)')
    axes[0].set_ylabel('Frequency')
    axes[0].set_title('Engagement Distribution', fontweight='bold')

    # Scatter plot (sample)
    sample = df.sample(min(1000, len(df)))
    scatter = axes[1].scatter(sample['engagement_score'],
                              sample['sentiment_score'],
                              c=sample['trading_signal'],
                              cmap='RdYlGn', alpha=0.6, s=30)
    axes[1].set_xlabel('Engagement Score')
    axes[1].set_ylabel('Sentiment Score')
    axes[1].set_title('Engagement vs Sentiment', fontweight='bold')
    axes[1].axhline(y=0, color='black', linestyle='--', alpha=0.3)
    plt.colorbar(scatter, ax=axes[1], label='Trading Signal')

    plt.tight_layout()
    plt.savefig('engagement_analysis.png', dpi=100)
    print("\n✓ Saved: engagement_analysis.png")
    plt.close()


def hashtag_analysis(df):
    """Analyze hashtag patterns"""
    print("\n" + "=" * 60)
    print("HASHTAG ANALYSIS")
    print("=" * 60)

    # Flatten hashtags
    all_hashtags = [tag.lower() for tags in df['hashtags'] for tag in tags]
    hashtag_counts = Counter(all_hashtags)

    print(f"\nTotal unique hashtags: {len(hashtag_counts)}")
    print("\nTop 20 Hashtags:")
    for tag, count in hashtag_counts.most_common(20):
        print(f"  #{tag}: {count}")

    # Hashtag sentiment
    hashtag_df = df.explode('hashtags')
    hashtag_sentiment = hashtag_df.groupby('hashtags').agg({
        'sentiment_score': ['mean', 'count'],
        'engagement_score': 'sum'
    }).round(3)
    hashtag_sentiment.columns = ['avg_sentiment', 'frequency', 'total_engagement']
    hashtag_sentiment = hashtag_sentiment[hashtag_sentiment['frequency'] >= 5]  # Min 5 occurrences
    hashtag_sentiment = hashtag_sentiment.sort_values('total_engagement', ascending=False)

    print("\nTop Hashtags by Engagement:")
    print(hashtag_sentiment.head(15))

    # Visualization
    top_20 = dict(hashtag_counts.most_common(20))

    plt.figure(figsize=(12, 8))
    plt.barh(range(len(top_20)), list(top_20.values()), color='teal', alpha=0.7)
    plt.yticks(range(len(top_20)), [f'#{tag}' for tag in top_20.keys()])
    plt.xlabel('Frequency')
    plt.title('Top 20 Hashtags', fontweight='bold', fontsize=14)
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.savefig('hashtag_frequency.png', dpi=100)
    print("\n✓ Saved: hashtag_frequency.png")
    plt.close()


def sentiment_analysis(df):
    """Deep dive into sentiment"""
    print("\n" + "=" * 60)
    print("SENTIMENT ANALYSIS")
    print("=" * 60)

    # Sentiment distribution
    bullish = (df['sentiment_score'] > 0).sum()
    bearish = (df['sentiment_score'] < 0).sum()
    neutral = (df['sentiment_score'] == 0).sum()

    print(f"\nSentiment Distribution:")
    print(f"  🐂 Bullish: {bullish} ({bullish / len(df) * 100:.1f}%)")
    print(f"  🐻 Bearish: {bearish} ({bearish / len(df) * 100:.1f}%)")
    print(f"  ➖ Neutral: {neutral} ({neutral / len(df) * 100:.1f}%)")

    # Extreme sentiments
    print(f"\nMost Bullish Tweets:")
    bullish_tweets = df.nlargest(5, 'sentiment_score')[['username', 'content', 'sentiment_score']]
    for idx, row in bullish_tweets.iterrows():
        print(f"\n@{row['username']} (Score: {row['sentiment_score']:.3f})")
        print(f"  {row['content'][:150]}...")

    print(f"\nMost Bearish Tweets:")
    bearish_tweets = df.nsmallest(5, 'sentiment_score')[['username', 'content', 'sentiment_score']]
    for idx, row in bearish_tweets.iterrows():
        print(f"\n@{row['username']} (Score: {row['sentiment_score']:.3f})")
        print(f"  {row['content'][:150]}...")

    # Visualization
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    # Distribution
    axes[0].hist(df['sentiment_score'], bins=50, color='purple', alpha=0.7, edgecolor='black')
    axes[0].axvline(x=0, color='red', linestyle='--', linewidth=2)
    axes[0].set_xlabel('Sentiment Score')
    axes[0].set_ylabel('Frequency')
    axes[0].set_title('Sentiment Distribution', fontweight='bold')

    # Pie chart
    sizes = [bullish, bearish, neutral]
    colors = ['#2ecc71', '#e74c3c', '#95a5a6']
    axes[1].pie(sizes, labels=['Bullish', 'Bearish', 'Neutral'],
                colors=colors, autopct='%1.1f%%', startangle=90)
    axes[1].set_title('Sentiment Breakdown', fontweight='bold')

    # Box plot by hour
    df['hour'] = df['timestamp'].dt.hour
    df.boxplot(column='sentiment_score', by='hour', ax=axes[2])
    axes[2].set_xlabel('Hour of Day')
    axes[2].set_ylabel('Sentiment Score')
    axes[2].set_title('Sentiment by Hour', fontweight='bold')
    plt.suptitle('')  # Remove auto title

    plt.tight_layout()
    plt.savefig('sentiment_analysis.png', dpi=100)
    print("\n✓ Saved: sentiment_analysis.png")
    plt.close()


def trading_signal_analysis(df):
    """Analyze trading signals"""
    print("\n" + "=" * 60)
    print("TRADING SIGNAL ANALYSIS")
    print("=" * 60)

    # Signal statistics
    print("\nSignal Statistics:")
    print(df['trading_signal'].describe())

    # High confidence signals
    high_conf = df[df['signal_confidence'] > 0.7]
    print(f"\nHigh Confidence Signals (>0.7): {len(high_conf)}")
    print(f"  Average signal: {high_conf['trading_signal'].mean():.3f}")

    # Strong signals
    strong_buy = df[(df['trading_signal'] > 0.3) & (df['signal_confidence'] > 0.5)]
    strong_sell = df[(df['trading_signal'] < -0.3) & (df['signal_confidence'] > 0.5)]

    print(f"\nStrong BUY signals: {len(strong_buy)}")
    print(f"Strong SELL signals: {len(strong_sell)}")

    # Recent signals (last 6 hours)
    recent_cutoff = df['timestamp'].max() - pd.Timedelta(hours=6)
    recent = df[df['timestamp'] >= recent_cutoff]

    if len(recent) > 0:
        weighted_signal = (recent['trading_signal'] * recent['signal_confidence']).sum() / recent[
            'signal_confidence'].sum()
        print(f"\nRecent Market Signal (last 6h):")
        print(f"  Weighted Signal: {weighted_signal:.3f}")
        print(f"  Sample Size: {len(recent)} tweets")

        if weighted_signal > 0.3:
            recommendation = "🟢 STRONG BUY"
        elif weighted_signal > 0.1:
            recommendation = "🟢 BUY"
        elif weighted_signal < -0.3:
            recommendation = "🔴 STRONG SELL"
        elif weighted_signal < -0.1:
            recommendation = "🔴 SELL"
        else:
            recommendation = "🟡 HOLD"

        print(f"  Recommendation: {recommendation}")

    # Visualization
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # Signal distribution
    axes[0, 0].hist(df['trading_signal'], bins=50, color='navy', alpha=0.7)
    axes[0, 0].axvline(x=0, color='red', linestyle='--', linewidth=2)
    axes[0, 0].set_xlabel('Trading Signal')
    axes[0, 0].set_ylabel('Frequency')
    axes[0, 0].set_title('Signal Distribution', fontweight='bold')

    # Confidence distribution
    axes[0, 1].hist(df['signal_confidence'], bins=50, color='orange', alpha=0.7)
    axes[0, 1].set_xlabel('Signal Confidence')
    axes[0, 1].set_ylabel('Frequency')
    axes[0, 1].set_title('Confidence Distribution', fontweight='bold')

    # Signal vs Confidence
    sample = df.sample(min(2000, len(df)))
    scatter = axes[1, 0].scatter(sample['signal_confidence'],
                                 sample['trading_signal'],
                                 c=sample['engagement_score'],
                                 cmap='viridis', alpha=0.5, s=20)
    axes[1, 0].axhline(y=0, color='red', linestyle='--', alpha=0.5)
    axes[1, 0].set_xlabel('Signal Confidence')
    axes[1, 0].set_ylabel('Trading Signal')
    axes[1, 0].set_title('Signal vs Confidence', fontweight='bold')
    plt.colorbar(scatter, ax=axes[1, 0], label='Engagement')

    # Time series
    hourly_signal = df.groupby(df['timestamp'].dt.hour)['trading_signal'].mean()
    axes[1, 1].plot(hourly_signal.index, hourly_signal.values,
                    marker='o', linewidth=2, color='darkred')
    axes[1, 1].axhline(y=0, color='black', linestyle='--', alpha=0.5)
    axes[1, 1].fill_between(hourly_signal.index, 0, hourly_signal.values,
                            where=(hourly_signal.values > 0), color='green', alpha=0.3)
    axes[1, 1].fill_between(hourly_signal.index, 0, hourly_signal.values,
                            where=(hourly_signal.values < 0), color='red', alpha=0.3)
    axes[1, 1].set_xlabel('Hour of Day')
    axes[1, 1].set_ylabel('Average Signal')
    axes[1, 1].set_title('Signal Trend Over Time', fontweight='bold')
    axes[1, 1].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('trading_signals.png', dpi=100)
    print("\n✓ Saved: trading_signals.png")
    plt.close()


def user_analysis(df):
    """Analyze top users"""
    print("\n" + "=" * 60)
    print("USER ANALYSIS")
    print("=" * 60)

    # Top users by tweet count
    top_users = df['username'].value_counts().head(15)
    print("\nTop 15 Users by Tweet Count:")
    print(top_users)

    # Top influencers by engagement
    user_engagement = df.groupby('username').agg({
        'engagement_score': 'sum',
        'likes': 'sum',
        'retweets': 'sum',
        'sentiment_score': 'mean'
    }).round(2)
    user_engagement = user_engagement.sort_values('engagement_score', ascending=False)

    print("\nTop 15 Influencers by Total Engagement:")
    print(user_engagement.head(15))

    # Most bullish/bearish users
    user_sentiment = df.groupby('username').agg({
        'sentiment_score': ['mean', 'count']
    })
    user_sentiment.columns = ['avg_sentiment', 'tweet_count']
    user_sentiment = user_sentiment[user_sentiment['tweet_count'] >= 3]  # Min 3 tweets

    print("\nMost Bullish Users (min 3 tweets):")
    print(user_sentiment.nlargest(10, 'avg_sentiment'))

    print("\nMost Bearish Users (min 3 tweets):")
    print(user_sentiment.nsmallest(10, 'avg_sentiment'))


def export_insights(df, output_file='insights_report.txt'):
    """Export comprehensive insights"""
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("=" * 70 + "\n")
        f.write(" " * 15 + "MARKET INTELLIGENCE INSIGHTS REPORT\n")
        f.write("=" * 70 + "\n\n")

        f.write(f"Generated: {pd.Timestamp.now()}\n")
        f.write(f"Dataset: {len(df):,} tweets\n")
        f.write(f"Period: {df['timestamp'].min()} to {df['timestamp'].max()}\n\n")

        # Add all analysis sections here...

    print(f"\n✓ Insights exported to: {output_file}")


def main():
    """Run complete analysis"""
    # Load data
    df = load_data()

    # Run all analyses
    basic_exploration(df)
    temporal_analysis(df)
    engagement_analysis(df)
    hashtag_analysis(df)
    sentiment_analysis(df)
    trading_signal_analysis(df)
    user_analysis(df)

    print("\n" + "=" * 60)
    print("✅ ANALYSIS COMPLETE!")
    print("=" * 60)
    print("\nGenerated files:")
    print("  • temporal_analysis.png")
    print("  • engagement_analysis.png")
    print("  • hashtag_frequency.png")
    print("  • sentiment_analysis.png")
    print("  • trading_signals.png")


if __name__ == "__main__":
    main()