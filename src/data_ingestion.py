import os
import sys

import pandas as pd
from sqlalchemy import create_engine
from sklearn.model_selection import train_test_split

from src.logger import get_logger
from src.custom_exception import CustomException

from config.database_config import DB_CONFIG
from config.paths_config import *


logger = get_logger(__name__)


class DataIngestion:

    def __init__(self, db_params, output_dir):

        self.db_params = db_params
        self.output_dir = output_dir

        os.makedirs(self.output_dir, exist_ok=True)

    def create_db_engine(self):

        try:

            connection_url = (
                f"postgresql+psycopg2://"
                f"{self.db_params['user']}:"
                f"{self.db_params['password']}@"
                f"{self.db_params['host']}:"
                f"{self.db_params['port']}/"
                f"{self.db_params['dbname']}"
            )

            engine = create_engine(connection_url)

            logger.info("Database engine created successfully.")

            return engine

        except Exception as e:

            logger.error(f"Error while creating database engine: {e}")

            raise CustomException(str(e), sys)

    def extract_data(self):

        try:

            engine = self.create_db_engine()

            query = "SELECT * FROM public.titanic"

            df = pd.read_sql_query(query, engine)

            logger.info("Data extracted successfully from PostgreSQL.")

            return df

        except Exception as e:

            logger.error(f"Error while extracting data: {e}")

            raise CustomException(str(e), sys)

    def save_data(self, df):

        try:

            train_df, test_df = train_test_split(
                df,
                test_size=0.2,
                random_state=42
            )

            train_df.to_csv(TRAIN_PATH, index=False)
            test_df.to_csv(TEST_PATH, index=False)

            logger.info("Train and test datasets saved successfully.")

        except Exception as e:

            logger.error(f"Error while saving data: {e}")

            raise CustomException(str(e), sys)

    def run(self):

        try:

            logger.info("Data Ingestion Pipeline Started")

            df = self.extract_data()

            logger.info(f"Dataset shape: {df.shape}")

            self.save_data(df)

            logger.info("Data Ingestion Pipeline Completed Successfully")

        except Exception as e:

            logger.error(f"Error in Data Ingestion Pipeline: {e}")

            raise CustomException(str(e), sys)


if __name__ == "__main__":

    data_ingestion = DataIngestion(DB_CONFIG, RAW_DIR)

    data_ingestion.run()