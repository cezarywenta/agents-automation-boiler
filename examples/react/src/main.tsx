import { createRoot } from 'react-dom/client';
import { add } from './math';
createRoot(document.getElementById('root')!).render(<main><h1>Engineering demo</h1><p>{add(2, 3)}</p></main>);
