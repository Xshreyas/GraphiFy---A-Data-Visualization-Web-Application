import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
import base64

class Visualizer:
    @staticmethod
    def csv_plot(df, g_type, pie_col):
        """Generates various types of plots from a DataFrame and returns a base64 image URL."""
        try:
            fig, ax = plt.subplots()

            if g_type == 'Bar':
                df.plot(kind='bar', ax=ax)
            elif g_type == 'Line':
                df.plot(kind='line', ax=ax)
            elif g_type == 'Scatter':
                if len(df.columns) >= 2:
                    df.plot(kind='scatter', x=df.columns[0], y=df.columns[1], ax=ax)
                else:
                    raise ValueError("Scatter plot requires at least two columns.")
            elif g_type == 'Box':
                df.plot(kind='box', ax=ax)
            elif g_type == 'Pie':
                if pie_col in df.columns:
                    df[pie_col].value_counts().plot(kind='pie', autopct='%1.1f%%', ax=ax)
                else:
                    raise ValueError("Pie chart requires exactly one column of data.")
            elif g_type == 'Area':
                df.plot(kind='area', ax=ax)
            else:
                raise ValueError("Invalid graph type provided.")

            img = io.BytesIO()
            fig.savefig(img, format='png', bbox_inches='tight')
            img.seek(0)
            plot_url = base64.b64encode(img.getvalue()).decode('utf8')
            
            plt.close(fig)  # Ensure the figure is closed
            return plot_url
        except Exception as e:
            plt.close(fig)  # Close the figure in case of error
            raise ValueError(f"Error creating {g_type} plot: {str(e)}")
