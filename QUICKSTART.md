# Hello World POC - Quick Start

## Purpose

Minimal TypeScript program to validate your Node.js/TypeScript development environment setup.

## Requirements

- Node.js 16+ (18+ recommended)
- npm (comes with Node.js)

## Installation and Execution

```bash
# Install dependencies
npm install

# Build TypeScript
npm run build

# Run the program
npm start

# Or do both in one command
npm run dev
```

## Expected Output

```
Hello World
```

## What This Validates

✅ Node.js is installed and in PATH  
✅ npm is working correctly  
✅ TypeScript compiler (tsc) can compile the source  
✅ Module resolution is configured properly  
✅ Node.js can execute compiled JavaScript  

## Project Structure

```
.
├── package.json        # Node.js project manifest
├── tsconfig.json       # TypeScript compiler configuration
├── src/
│   └── index.ts       # Main entry point (TypeScript source)
└── dist/              # Compiled JavaScript output (generated)
    └── index.js
```

## Troubleshooting

**"tsc: command not found"**
- Run `npm install` first to install TypeScript locally

**"Cannot find module"**
- Verify `tsconfig.json` is present
- Check that `dist/` directory was created after `npm run build`

**No output when running npm start**
- Ensure `npm run build` completed without errors
- Check that `dist/index.js` exists

## Next Steps

This POC is independent from the TLS & Quantum-Safe Readiness Monitor project (see main README.md). Once your environment is validated, you can proceed with more complex development work.
