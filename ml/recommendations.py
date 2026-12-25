def get_cluster_recommendations(cluster_id):

    recommendations = {
        0: {
            "segment_name": "Younger Low-Spend Customers",
            "strategies": [
                "Offer affordable product bundles.",
                "Use introductory discounts to encourage purchases.",
                "Promote popular products through web channels."
            ]
        },

        1: {
            "segment_name": "High-Value Customers",
            "strategies": [
                "Provide exclusive product recommendations.",
                "Offer premium product bundles.",
                "Introduce loyalty rewards and personalized campaigns."
            ]
        },

        2: {
            "segment_name": "Deal-Oriented Customers",
            "strategies": [
                "Provide targeted promotional offers.",
                "Create value-for-money product bundles.",
                "Promote seasonal discounts."
            ]
        },

        3: {
            "segment_name": "Lower-Spend Customers",
            "strategies": [
                "Recommend affordable complementary products.",
                "Use personalized product suggestions.",
                "Encourage repeat purchases through targeted offers."
            ]
        }
    }

    if cluster_id not in recommendations:
        raise ValueError("Invalid cluster ID")

    return recommendations[cluster_id]