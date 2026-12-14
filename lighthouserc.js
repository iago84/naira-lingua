module.exports = {
  ci: {
    collect: {
      startServerCommand: "python -m http.server 4173 --bind 127.0.0.1",
      startServerReadyPattern: "Serving HTTP",
      url: ["http://127.0.0.1:4173/", "http://127.0.0.1:4173/studio.html"],
      numberOfRuns: 1,
      settings: { preset: "desktop" }
    },
    assert: {
      preset: "lighthouse:recommended",
      assertions: {
        "categories:performance": ["warn", { minScore: 0.75 }],
        "categories:accessibility": ["error", { minScore: 0.90 }],
        "categories:best-practices": ["warn", { minScore: 0.90 }],
        "categories:seo": ["warn", { minScore: 0.90 }],
        "resource-summary:total:byte-weight": ["warn", { maxNumericValue: 2500000 }],
        "resource-summary:total:requests": ["warn", { maxNumericValue: 80 }]
      }
    },
    upload: { target: "temporary-public-storage" }
  }
};
