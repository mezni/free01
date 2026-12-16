import { RouterProvider } from "react-router-dom";
import { router } from "./app/router";
import { ProjectsProvider } from "./features/projects/context/ProjectsContext";

function App() {
  return (
    <ProjectsProvider>
      <RouterProvider router={router} />
    </ProjectsProvider>
  );
}

export default App;
