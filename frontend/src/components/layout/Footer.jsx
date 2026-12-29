
import {
  BriefcaseBusiness,
  Code,
  Users,
  MessageCircle,
} from "lucide-react";

import { Link } from "react-router-dom";

function Footer() {
  return (
    <footer className="bg-gray-950 text-gray-300">
      <div className="mx-auto grid max-w-7xl gap-10 px-6 py-14 sm:grid-cols-2 lg:grid-cols-4">

        <div>
          <Link to="/" className="flex items-center gap-2 text-white">
            <BriefcaseBusiness className="h-7 w-7 text-blue-500" />
            <span className="text-2xl font-bold">JobNest</span>
          </Link>

          <p className="mt-4 max-w-xs text-sm leading-6 text-gray-400">
            Discover opportunities, connect with companies, and build
            the career you've always wanted.
          </p>

          <div className="mt-5 flex gap-4">
            <a href="https://github.com" aria-label="GitHub" className="hover:text-white">
              <Code size={19} />
            </a>

            <a href="https://linkedin.com" aria-label="LinkedIn" className="hover:text-white">
              <Users size={19} />
            </a>

            <a href="https://twitter.com" aria-label="Twitter" className="hover:text-white">
              <MessageCircle size={19} />
            </a>
          </div>
        </div>

        <div>
          <h3 className="font-semibold text-white">For Candidates</h3>
          <ul className="mt-5 space-y-3 text-sm text-gray-400">
            <li><Link to="/jobs">Browse Jobs</Link></li>
            <li><Link to="/login">My Applications</Link></li>
            <li><Link to="/login">Saved Jobs</Link></li>
            <li><Link to="/register">Create Account</Link></li>
          </ul>
        </div>

        <div>
          <h3 className="font-semibold text-white">For Employers</h3>
          <ul className="mt-5 space-y-3 text-sm text-gray-400">
            <li><Link to="/register">Post a Job</Link></li>
            <li><Link to="/login">Manage Jobs</Link></li>
            <li><Link to="/login">View Applications</Link></li>
          </ul>
        </div>

        <div>
          <h3 className="font-semibold text-white">JobNest</h3>
          <ul className="mt-5 space-y-3 text-sm text-gray-400">
            <li><Link to="/">About Us</Link></li>
            <li><Link to="/">Contact</Link></li>
            <li><Link to="/">Privacy Policy</Link></li>
            <li><Link to="/">Terms of Service</Link></li>
          </ul>
        </div>

      </div>

      <div className="border-t border-gray-800">
        <div className="mx-auto flex max-w-7xl flex-col justify-between gap-3 px-6 py-6 text-sm text-gray-500 sm:flex-row">
          <p>© {new Date().getFullYear()} JobNest. All rights reserved.</p>
          <p>Connecting talent with opportunity.</p>
        </div>
      </div>
    </footer>
  );
}

export default Footer;
