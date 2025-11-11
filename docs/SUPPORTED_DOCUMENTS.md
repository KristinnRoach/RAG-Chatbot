# Supported Document Types

## Priority File Types

- [x] JavaScript (.js, .jsx)
- [x] TypeScript (.ts, .tsx)
- [x] Markdown (.md)
- [x] JSON (.json)

## Currently Supported

### Documents

- [x] PDF (.pdf)
- [x] Word Documents (.docx)
- [x] RTF (.rtf)
- [x] Plain Text (.txt)
- [x] CSV (.csv)

### Code Files

- [x] Python (.py)
- [x] HTML (.html, .htm)
- [x] CSS (.css)
- [x] SCSS (.scss)
- [x] SASS (.sass)
- [x] SQL (.sql)
- [x] Shell Scripts (.sh, .bash)

### Data/Config Files

- [x] YAML (.yaml, .yml)
- [x] XML (.xml)
- [x] SVG (.svg)

## Not Yet Supported

### Web Content

- [ ] Web URLs (scrape and index)
- [ ] RSS Feeds

### Additional Code Files

- [ ] GraphQL (.graphql, .gql)
- [ ] Vue (.vue)
- [ ] Svelte (.svelte)

## Implementation Notes

- All text-based files use `TextLoader` from LangChain
- Binary formats (PDF, DOCX) require specialized loaders
- Web URLs would require `WebBaseLoader` and internet access
