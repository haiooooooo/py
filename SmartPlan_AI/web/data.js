globalThis.SMARTPLAN_DATA = {
  "courses": [
    {
      "code": "PRG101",
      "name": "Kỹ thuật lập trình",
      "credits": 3,
      "difficulty": 2,
      "weekly_sessions": 2,
      "prerequisites": []
    },
    {
      "code": "MAT101",
      "name": "Toán rời rạc",
      "credits": 3,
      "difficulty": 3,
      "weekly_sessions": 2,
      "prerequisites": []
    },
    {
      "code": "STA101",
      "name": "Xác suất thống kê",
      "credits": 3,
      "difficulty": 3,
      "weekly_sessions": 2,
      "prerequisites": []
    },
    {
      "code": "DSA201",
      "name": "Cấu trúc dữ liệu và giải thuật",
      "credits": 4,
      "difficulty": 4,
      "weekly_sessions": 2,
      "prerequisites": [
        "PRG101"
      ]
    },
    {
      "code": "DBS201",
      "name": "Cơ sở dữ liệu",
      "credits": 3,
      "difficulty": 3,
      "weekly_sessions": 2,
      "prerequisites": [
        "PRG101"
      ]
    },
    {
      "code": "SWE201",
      "name": "Công nghệ phần mềm",
      "credits": 3,
      "difficulty": 3,
      "weekly_sessions": 2,
      "prerequisites": [
        "PRG101"
      ]
    },
    {
      "code": "WEB201",
      "name": "Phát triển ứng dụng web",
      "credits": 3,
      "difficulty": 3,
      "weekly_sessions": 2,
      "prerequisites": [
        "PRG101",
        "DBS201"
      ]
    },
    {
      "code": "AI201",
      "name": "Trí tuệ nhân tạo",
      "credits": 3,
      "difficulty": 4,
      "weekly_sessions": 2,
      "prerequisites": [
        "DSA201",
        "MAT101"
      ]
    },
    {
      "code": "ML301",
      "name": "Máy học",
      "credits": 3,
      "difficulty": 5,
      "weekly_sessions": 3,
      "prerequisites": [
        "AI201",
        "STA101"
      ]
    },
    {
      "code": "BN301",
      "name": "Mô hình xác suất và mạng Bayes",
      "credits": 3,
      "difficulty": 4,
      "weekly_sessions": 2,
      "prerequisites": [
        "AI201",
        "STA101"
      ]
    },
    {
      "code": "ETH301",
      "name": "Đạo đức và AI có trách nhiệm",
      "credits": 2,
      "difficulty": 2,
      "weekly_sessions": 1,
      "prerequisites": [
        "AI201"
      ]
    },
    {
      "code": "PM301",
      "name": "Quản lý dự án CNTT",
      "credits": 3,
      "difficulty": 3,
      "weekly_sessions": 2,
      "prerequisites": [
        "SWE201"
      ]
    },
    {
      "code": "DE301",
      "name": "Kỹ thuật dữ liệu",
      "credits": 3,
      "difficulty": 4,
      "weekly_sessions": 2,
      "prerequisites": [
        "DBS201",
        "STA101"
      ]
    },
    {
      "code": "CV401",
      "name": "Thị giác máy tính",
      "credits": 3,
      "difficulty": 5,
      "weekly_sessions": 3,
      "prerequisites": [
        "ML301"
      ]
    },
    {
      "code": "NLP401",
      "name": "Xử lý ngôn ngữ tự nhiên",
      "credits": 3,
      "difficulty": 5,
      "weekly_sessions": 3,
      "prerequisites": [
        "ML301"
      ]
    },
    {
      "code": "RL401",
      "name": "Học tăng cường",
      "credits": 3,
      "difficulty": 5,
      "weekly_sessions": 3,
      "prerequisites": [
        "AI201",
        "STA101"
      ]
    },
    {
      "code": "CAP401",
      "name": "Đồ án ứng dụng AI",
      "credits": 5,
      "difficulty": 5,
      "weekly_sessions": 3,
      "prerequisites": [
        "ML301",
        "WEB201",
        "PM301",
        "ETH301"
      ]
    }
  ],
  "model": {
    "features": [
      "attendance_rate",
      "self_study_hours",
      "prior_gpa",
      "failed_courses",
      "missed_assignments",
      "sleep_hours",
      "credits",
      "commute_minutes"
    ],
    "mean": [
      0.80890444,
      9.66178889,
      2.80465556,
      0.65444444,
      1.15111111,
      6.78336111,
      16.495,
      40.3425
    ],
    "scale": [
      0.12189821,
      5.54111789,
      0.61337744,
      0.81345096,
      1.08446038,
      0.96725895,
      4.60651441,
      25.86918436
    ],
    "coefficient": [
      0.89603145,
      0.67170193,
      0.91900115,
      -0.77307328,
      -0.82801512,
      0.50614795,
      -0.27319571,
      -0.31405127
    ],
    "intercept": -0.01335272,
    "positive_class": "pass"
  },
  "evaluation": {
    "dataset_rows": 2400,
    "test_rows": 600,
    "positive_rate": 0.5071,
    "deployed_model": "Logistic Regression",
    "metrics": {
      "Logistic Regression": {
        "accuracy": 0.8,
        "precision": 0.8262,
        "recall": 0.7664,
        "f1": 0.7952,
        "roc_auc": 0.8863
      },
      "Decision Tree": {
        "accuracy": 0.6983,
        "precision": 0.7173,
        "recall": 0.6678,
        "f1": 0.6917,
        "roc_auc": 0.7661
      },
      "Random Forest": {
        "accuracy": 0.7817,
        "precision": 0.8014,
        "recall": 0.7566,
        "f1": 0.7783,
        "roc_auc": 0.8705
      }
    },
    "confusion_matrix": [
      [
        247,
        49
      ],
      [
        71,
        233
      ]
    ],
    "seed": 121033,
    "data_type": "synthetic"
  }
};
