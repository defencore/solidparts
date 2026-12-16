import { createRoot } from 'react-dom/client'
import App from './App'
import { initialCatalog } from './catalogData'
import './styles.css'
import './details.css'

const root = createRoot(document.getElementById('root')!)
initialCatalog()
  .then(data => root.render(<App data={data} />))
  .catch(() => root.render(<div className="initial" role="alert">
    <h1>Library unavailable</h1>
    <p>Check your connection and reload the page.</p>
    <button className="button" onClick={() => location.reload()}>Try again</button>
  </div>))
