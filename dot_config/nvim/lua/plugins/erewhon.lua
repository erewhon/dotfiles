return {
	-- Override LazyVim's LSP diagnostic display: no persistent inline text,
	-- only show virtual lines on the current cursor line
	{
		"neovim/nvim-lspconfig",
		opts = {
			diagnostics = {
				virtual_text = false,
				virtual_lines = { current_line = true },
			},
			servers = {
				-- Replace fwcd's kotlin-language-server (unmaintained; find-references
				-- brute-forces the project and times out, and its JVM was orphaned on
				-- exit) with JetBrains' official IntelliJ-based kotlin-lsp. Mason
				-- installs it as "kotlin-lsp"; it bundles its own JRE.
				kotlin_language_server = { enabled = false },
				kotlin_lsp = {
					-- Mason's kotlin-lsp package ships the binary as intellij-server;
					-- older nvim-lspconfig still says "kotlin-lsp", so pin it here.
					cmd = { "intellij-server", "--stdio" },
					-- Big JVM; wait up to 3s for a clean shutdown, then force-kill so
					-- nvim never leaves it running after exit.
					exit_timeout = 3000,
				},
			},
		},
	},

	-- Code navigation extras on top of LazyVim's fzf extra (which already
	-- maps gd/gr/gI/gy and <leader>ss/sS): call hierarchy, and grep/find
	-- across every project under ~/code instead of just the current root.
	{
		"ibhagwan/fzf-lua",
		keys = {
			{ "gai", "<cmd>FzfLua lsp_incoming_calls<cr>", desc = "Calls Incoming (who calls this)" },
			{ "gao", "<cmd>FzfLua lsp_outgoing_calls<cr>", desc = "Calls Outgoing (what this calls)" },
			{
				"<leader>sP",
				function() require("fzf-lua").live_grep({ cwd = vim.fn.expand("~/code") }) end,
				desc = "Grep (all projects)",
			},
			{
				"<leader>fP",
				function() require("fzf-lua").files({ cwd = vim.fn.expand("~/code") }) end,
				desc = "Find Files (all projects)",
			},
		},
	},

	{
		"nvim-orgmode/orgmode",
		event = "VeryLazy",
		ft = { "org" },
		config = function()
			require("orgmode").setup({
				org_agenda_files = "~/orgfiles/**/*",
				org_default_notes_file = "~/orgfiles/refile.org",
			})
		end,
	},

	-- Rainbow-colored matching brackets/parens
	{
		"HiPhish/rainbow-delimiters.nvim",
		event = "BufReadPost",
	},

	-- LSP progress spinners
	{
		"j-hui/fidget.nvim",
		event = "LspAttach",
		opts = {},
	},

	-- Make your code dissolve (Game of Life) or rain down
	{
		"Eandrju/cellular-automaton.nvim",
		keys = {
			{ "<leader>fml", "<cmd>CellularAutomaton make_it_rain<CR>", desc = "Make it rain" },
			{ "<leader>gol", "<cmd>CellularAutomaton game_of_life<CR>", desc = "Game of Life" },
		},
	},

	-- Inline color previews for hex codes, CSS, etc.
	{
		"NvChad/nvim-colorizer.lua",
		event = "BufReadPost",
		opts = {
			user_default_options = {
				names = false,
				css = true,
				tailwind = true,
			},
		},
	},

	-- Cursorline/signcolumn changes color based on mode
	{
		"rasulomaroff/reactive.nvim",
		event = "VeryLazy",
		opts = {
			load = { "catppuccin-mocha-cursor", "catppuccin-mocha-cursorline" },
		},
	},

	-- Dim inactive code blocks
	{
		"folke/twilight.nvim",
		cmd = { "Twilight", "TwilightEnable" },
		opts = {},
	},

	-- Distraction-free coding mode
	{
		"folke/zen-mode.nvim",
		cmd = "ZenMode",
		keys = {
			{ "<leader>z", "<cmd>ZenMode<CR>", desc = "Zen Mode" },
		},
		opts = {
			plugins = {
				twilight = { enabled = true },
			},
		},
	},

	-- Visualize undo history as a tree, browse and restore any state
	{
		"mbbill/undotree",
		keys = {
			{ "<leader>U", "<cmd>UndotreeToggle<CR>", desc = "Undotree" },
		},
	},

	-- Scrollbar with diagnostic/git/search markers
	{
		"lewis6991/satellite.nvim",
		event = "BufReadPost",
		opts = {},
	},

	-- NOTE: Olical/nfnl (Fennel for Neovim) was in the old plugins.lua.
	-- Re-add here if you want to write nvim config in Fennel again.

	-- Disable render-markdown by default (use :RenderMarkdown toggle to enable)
	{
		"MeanderingProgrammer/render-markdown.nvim",
		opts = {
			enabled = false,
		},
	},

	-- Fancy markdown rendering (LaTeX, tables, links, headings)
	{
		"OXY2DEV/markview.nvim",
		ft = { "markdown", "quarto", "rmd", "typst" },
		dependencies = {
			"nvim-treesitter/nvim-treesitter",
			"nvim-mini/mini.icons",
		},
		opts = {},
	},
}
