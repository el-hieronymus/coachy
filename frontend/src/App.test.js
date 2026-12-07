import { render, screen } from '@testing-library/react';
import App from './App';

test('renders main heading', () => {
  render(<App />);
  const heading = screen.getByText(/Coachy Services/i);
  expect(heading).toBeInTheDocument();
});

test('renders a link back to the top of the page', () => {
  render(<App />);

  const top = document.getElementById('top');
  const backToTopLink = screen.getByRole('link', { name: 'Nach oben' });

  expect(top).toBeInTheDocument();
  expect(backToTopLink).toHaveAttribute('href', '#top');
});
