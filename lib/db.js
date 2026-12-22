import { neon } from '@neondatabase/serverless';
let s; export const sql = (...a) => (s ||= neon(process.env.DATABASE_URL || process.env.POSTGRES_URL))(...a);
