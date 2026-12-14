import { createRoot } from 'react-dom/client'
import App from './App'
import './styles.css'
import './details.css'

const root = createRoot(document.getElementById('root')!)
fetch('./data/catalog.json')
  .then(response => {
    if (!response.ok) throw new Error('Could not load catalog')
    return response.json()
  })
  .then(data => root.render(<App data={data} />))
  .catch(() => root.render(<div className="initial" role="alert">
    <h1>Library unavailable</h1>
    <p>Check your connection and reload the page.</p>
    <button className="button" onClick={() => location.reload()}>Try again</button>
  </div>))
