import fs from 'node:fs';
export const historicalReceiptSchema=JSON.parse(fs.readFileSync(new URL('./site/receipt.schema.json',import.meta.url)));
export const mcpReceiptSchema=JSON.parse(fs.readFileSync(new URL('./receipt-mcp.schema.json',import.meta.url)));
export const supportedReceiptSchema={oneOf:[historicalReceiptSchema,mcpReceiptSchema]};
